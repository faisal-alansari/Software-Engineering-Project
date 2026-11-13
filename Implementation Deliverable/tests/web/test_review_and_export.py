"""Review, approval gate, reopen and export (FR-09, FR-12, FR-14 to FR-20, FR-24)."""

import csv

import pymupdf


def item_id(drawing, number):
    return next(item["id"] for item in drawing["items"] if item["number"] == number)


def resolve_review(client, drawing, status="Include"):
    client.patch(f"/api/items/{item_id(drawing, 3)}", json={"status": status})


def approve(client, drawing, checked=True):
    return client.post(f"/api/drawings/{drawing['id']}/approve", json={"missed_equipment_checked": checked})


def test_status_change_keeps_system_suggestion_and_is_logged(client, drawing):
    excluded = item_id(drawing, 2)
    item = client.patch(f"/api/items/{excluded}", json={"status": "Include"}).json()
    assert item["status"] == "Include" and item["initial_status"] == "Exclude" and item["changed_by_user"]
    changes = client.get(f"/api/items/{excluded}/changes").json()
    assert [(c["field"], c["old"], c["new"]) for c in changes] == [("status", "Exclude", "Include")]
    counts = client.get(f"/api/drawings/{drawing['id']}").json()["counts"]
    assert counts["exclude_to_include"] == 1 and counts["corrections"] == 1


def test_user_cannot_set_review(client, drawing):
    response = client.patch(f"/api/items/{item_id(drawing, 1)}", json={"status": "Review"})
    assert response.status_code == 422


def test_tag_edit_keeps_model_reading(client, drawing):
    item = client.patch(f"/api/items/{item_id(drawing, 3)}", json={"tag": " PI-12 "}).json()
    assert item["tag"] == "PI-12" and item["tag_model"] == ""


def test_approval_needs_no_review_left_and_the_missed_equipment_check(client, drawing):
    blocked = approve(client, drawing)
    assert blocked.status_code == 409 and "1 item(s) are still Review" in blocked.json()["error"]
    resolve_review(client, drawing)
    assert approve(client, drawing, checked=False).status_code == 422
    assert approve(client, drawing).json()["state"] == "approved"


def test_hidden_review_item_does_not_block_approval(client, drawing):
    client.patch(f"/api/items/{item_id(drawing, 3)}", json={"hidden": True})
    assert approve(client, drawing).status_code == 200


def test_no_edits_after_approval_until_reopened(client, drawing):
    resolve_review(client, drawing)
    approve(client, drawing)
    assert client.patch(f"/api/items/{item_id(drawing, 1)}", json={"status": "Exclude"}).status_code == 409
    client.post(f"/api/drawings/{drawing['id']}/export")
    reopened = client.post(f"/api/drawings/{drawing['id']}/reopen").json()
    assert reopened["state"] == "in_review" and reopened["export_outdated"]
    assert client.patch(f"/api/items/{item_id(drawing, 1)}", json={"status": "Exclude"}).status_code == 200


def test_export_needs_approval(client, drawing):
    assert client.post(f"/api/drawings/{drawing['id']}/export").status_code == 409


def test_export_files_contain_only_visible_items_and_mark_include(client, drawing):
    resolve_review(client, drawing, "Exclude")
    client.patch(f"/api/items/{item_id(drawing, 2)}", json={"hidden": True})  # "not equipment"
    approve(client, drawing)
    assert client.post(f"/api/drawings/{drawing['id']}/export").json()["exported"]

    items_csv = client.get(f"/drawings/{drawing['id']}/export/csv")
    assert items_csv.status_code == 200
    assert "drawing_page1_items.csv" in items_csv.headers["content-disposition"]
    rows = list(csv.DictReader(items_csv.text.splitlines()))
    assert list(rows[0]) == ["file_name", "page_no", "type", "tag", "status"]
    assert {row["file_name"] for row in rows} == {"drawing.png"}  # the user's name, not the stored "original.png"
    assert [(row["tag"], row["status"]) for row in rows] == [("HV-101", "Include"), ("", "Exclude")]
    assert client.get(f"/drawings/{drawing['id']}/export/include").status_code == 404  # no second CSV

    pdf = pymupdf.open(stream=client.get(f"/drawings/{drawing['id']}/export/pdf").content, filetype="pdf")
    assert len(pdf[0].get_drawings()) == 1  # one mark: the one Include item
