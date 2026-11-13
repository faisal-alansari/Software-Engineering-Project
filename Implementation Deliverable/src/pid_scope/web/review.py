"""Review, approval and export of one drawing (FR-07, FR-09, FR-12, FR-14 to FR-20, FR-24).

The user changes statuses and tags, hides items that are not equipment,
then approves. Approval is the gate before export: no Review item may be
left, because the export must show only items a person has decided (K01).
"""

import logging
from dataclasses import dataclass
from pathlib import Path

from sqlalchemy.orm import Session

from pid_scope.core.marking_export import ExportError, ExportFiles, export_drawing
from pid_scope.core.models import Box, FinalItem, Item, Settings
from pid_scope.web import files
from pid_scope.web.db import APPROVED, EXCLUDE, IN_REVIEW, INCLUDE, REVIEW, Change, Drawing, ItemRow, now
from pid_scope.web.drawings import ActionError, NotFound, get_drawing

log = logging.getLogger(__name__)

# FR-09: the user decides Include or Exclude. Review is only ever a system suggestion.
USER_STATUSES = (INCLUDE, EXCLUDE)
MAX_TAG_LENGTH = 120


def get_item(db: Session, session_id: str, item_id: int) -> ItemRow:
    item = db.get(ItemRow, item_id)
    if item is None or item.drawing.session_id != session_id:
        raise NotFound("Item")
    return item


def update_item(db: Session, session_id: str, item_id: int, status: str | None = None,
                tag: str | None = None, hidden: bool | None = None) -> ItemRow:
    """Change an item's status, tag or "not equipment" flag. Every change is logged (FR-15)."""
    item = get_item(db, session_id, item_id)
    if item.drawing.state != IN_REVIEW:
        raise ActionError("This drawing is not in review. Reopen it to make changes.")

    if status is not None:
        if status not in USER_STATUSES:
            raise ActionError("Status must be Include or Exclude.", 422)
        _set(db, item, "status", status)
        item.changed_by_user = item.status != item.initial_status
    if tag is not None:
        tag = tag.strip()
        if len(tag) > MAX_TAG_LENGTH:
            raise ActionError(f"A tag can have at most {MAX_TAG_LENGTH} characters.", 422)
        _set(db, item, "tag", tag)  # the model's reading stays in tag_model (FR-14)
    if hidden is not None:
        _set(db, item, "hidden", hidden)  # FR-12: kept in storage and can be undone
    db.commit()
    return item


def _set(db: Session, item: ItemRow, field: str, value) -> None:
    old = getattr(item, field)
    if old == value:
        return
    setattr(item, field, value)
    db.add(Change(item=item, field=field, old=str(old), new=str(value)))
    log.info("item %s: %s %r -> %r", item.id, field, old, value)


def visible_items(drawing: Drawing) -> list[ItemRow]:
    """Items that count: "not equipment" items are left out of counts, approval and export."""
    return [item for item in drawing.items if not item.hidden]


@dataclass
class Counts:
    """FR-24 (per drawing): where the system and the user agree or differ."""

    include: int
    exclude: int
    review: int
    hidden: int
    corrections: int  # final status differs from the system's first suggestion
    exclude_to_include: int  # the costly error: a real scope item the system left out
    review_rate: float  # share of items the system could not decide
    correction_rate: float


def counts(drawing: Drawing) -> Counts:
    items = visible_items(drawing)
    total = len(items) or 1
    decided_by_system = [item for item in items if item.initial_status != REVIEW]
    corrections = [item for item in decided_by_system if item.status != item.initial_status]
    return Counts(
        include=sum(item.status == INCLUDE for item in items),
        exclude=sum(item.status == EXCLUDE for item in items),
        review=sum(item.status == REVIEW for item in items),
        hidden=len(drawing.items) - len(items),
        corrections=len(corrections),
        exclude_to_include=sum(item.initial_status == EXCLUDE and item.status == INCLUDE for item in items),
        review_rate=round(sum(item.initial_status == REVIEW for item in items) / total, 3),
        correction_rate=round(len(corrections) / (len(decided_by_system) or 1), 3),
    )


def approve(db: Session, session_id: str, drawing_id: int, missed_equipment_checked: bool) -> Drawing:
    """FR-18 approval gate: every item decided, and the user confirms they looked for missed equipment."""
    drawing = get_drawing(db, session_id, drawing_id)
    if drawing.state != IN_REVIEW:
        raise ActionError("Only a drawing in review can be approved.")
    left = sum(item.status == REVIEW for item in visible_items(drawing))
    if left:
        raise ActionError(f"{left} item(s) are still Review. Decide each one as Include or Exclude first.")
    if not missed_equipment_checked:
        raise ActionError("Please confirm that you checked the drawing for equipment the system missed.", 422)
    drawing.state = APPROVED
    db.commit()
    log.info("drawing %s approved", drawing.id)
    return drawing


def reopen(db: Session, session_id: str, drawing_id: int) -> Drawing:
    """FR-19: back to review; an existing export is marked outdated."""
    drawing = get_drawing(db, session_id, drawing_id)
    if drawing.state != APPROVED:
        raise ActionError("Only an approved drawing can be reopened.")
    drawing.state = IN_REVIEW
    drawing.export_outdated = drawing.exported_at is not None
    db.commit()
    return drawing


def export(db: Session, session_id: str, drawing_id: int, core_settings: Settings) -> ExportFiles:
    """FR-20: annotated PDF and both CSV files, made by the core from the approved statuses."""
    drawing = get_drawing(db, session_id, drawing_id)
    if drawing.state != APPROVED:
        raise ActionError("Approve the drawing before exporting it.")
    final_items = [
        FinalItem(item=Item(id=row.number, item_class=row.item_class,
                            box=Box(row.xmin, row.ymin, row.xmax, row.ymax), tag=row.tag),
                  status=row.status, kind=row.kind)
        for row in visible_items(drawing)
    ]
    out_dir = files.export_dir(Path(drawing.page_image), drawing.page_no)
    try:
        result = export_drawing(Path(drawing.upload.stored_path), drawing.page_no, final_items, core_settings,
                                out_dir)
    except ExportError as error:
        raise ActionError(f"Export failed: {error}") from error
    drawing.exported_at, drawing.export_outdated = now(), False
    db.commit()
    log.info("drawing %s exported (%d items)", drawing.id, len(final_items))
    return result


def export_file(drawing: Drawing, kind: str) -> Path:
    """Path of one export file, if it exists. kind: "pdf", "all" or "include"."""
    if drawing.exported_at is None:
        raise ActionError("This drawing has not been exported yet.", 404)
    folder = files.export_dir(Path(drawing.page_image), drawing.page_no)
    suffix = {"pdf": "_annotated.pdf", "all": "_all_items.csv", "include": "_include_items.csv"}.get(kind)
    matches = list(folder.glob(f"*{suffix}")) if suffix else []
    if not matches:
        raise NotFound("Export file")
    return matches[0]
