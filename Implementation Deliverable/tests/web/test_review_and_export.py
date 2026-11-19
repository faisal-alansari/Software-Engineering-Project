"""Review, approval gate, reopen and export (FR-09, FR-12, FR-14 to FR-20, FR-24)."""

import csv

import pymupdf


def item_id(drawing, number):
    return next(item["id"] for item in drawing["items"] if item["number"] == number)


def approve(client, drawing, checked=True):
    return client.post(f"/api/drawings/{drawing['id']}/approve", json={"missed_equipment_checked": checked})


def test_exclude_keeps_first_status_and_is_logged(client, drawing):
    item_2 = item_id(drawing, 2)
    item = client.patch(f"/api/items/{item_2}", json={"status": "Exclude"}).json()
    assert item["status"] == "Exclude" and item["initial_status"] == "Include" and item["changed_by_user"]
    changes = client.get(f"/api/items/{item_2}/changes").json()
    assert [(c["field"], c["old"], c["new"]) for c in changes] == [("status", "Include", "Exclude")]
    counts = client.get(f"/api/drawings/{drawing['id']}").json()["counts"]
    assert counts["exclude"] == 1 and counts["corrections"] == 1


def test_only_include_or_exclude_can_be_set(client, drawing):
    response = client.patch(f"/api/items/{item_id(drawing, 1)}", json={"status": "Review"})
    assert response.status_code == 422


def test_typed_tag_keeps_system_reading(client, drawing):
    item = client.patch(f"/api/items/{item_id(drawing, 3)}", json={"tag": " 11MBN41 CP001 "}).json()
    assert item["tag"] == "11MBN41 CP001" and item["tag_model"] == ""


def test_approval_needs_the_missed_tags_check(client, drawing):
    assert approve(client, drawing, checked=False).status_code == 422
    assert approve(client, drawing).json()["state"] == "approved"


def test_no_edits_after_approval_until_reopened(client, drawing):
    approve(client, drawing)
    assert client.patch(f"/api/items/{item_id(drawing, 1)}", json={"status": "Exclude"}).status_code == 409
    client.post(f"/api/drawings/{drawing['id']}/export")
    reopened = client.post(f"/api/drawings/{drawing['id']}/reopen").json()
    assert reopened["state"] == "in_review" and reopened["export_outdated"]
    assert client.patch(f"/api/items/{item_id(drawing, 1)}", json={"status": "Exclude"}).status_code == 200


def test_export_needs_approval(client, drawing):
    assert client.post(f"/api/drawings/{drawing['id']}/export").status_code == 409


def test_export_files_contain_only_visible_items_and_mark_include(client, drawing):
    client.patch(f"/api/items/{item_id(drawing, 3)}", json={"status": "Exclude"})
    client.patch(f"/api/items/{item_id(drawing, 2)}", json={"hidden": True})  # "not a tag"
    client.patch(f"/api/items/{item_id(drawing, 1)}", json={"tag": "11MBA10 AA101"})
    approve(client, drawing)
    assert client.post(f"/api/drawings/{drawing['id']}/export").json()["exported"]

    items_csv = client.get(f"/drawings/{drawing['id']}/export/csv")
    assert items_csv.status_code == 200
    assert "drawing_page1_items.csv" in items_csv.headers["content-disposition"]
    rows = list(csv.DictReader(items_csv.text.splitlines()))
    assert list(rows[0]) == ["file_name", "page_no", "type", "tag", "status"]
    assert {row["file_name"] for row in rows} == {"drawing.png"}  # the user's name, not the stored "original.png"
    assert [(row["type"], row["tag"], row["status"]) for row in rows] == [
        ("Control Valve", "11MBA10 AA101", "Include"), ("Instrument DCS", "", "Exclude")]
    assert client.get(f"/drawings/{drawing['id']}/export/include").status_code == 404  # no second CSV

    pdf = pymupdf.open(stream=client.get(f"/drawings/{drawing['id']}/export/pdf").content, filetype="pdf")
    assert len(pdf[0].get_drawings()) == 1  # one mark: the one Include item
