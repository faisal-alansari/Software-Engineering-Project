"""Data shapes used by every step of the pipeline.

Keeping them in one place means each step agrees on what an "item" or a
"box" is, and the steps can be read without guessing the data layout.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Box:
    """A rectangle in pixels: (xmin, ymin) is top-left, (xmax, ymax) is bottom-right."""

    xmin: float
    ymin: float
    xmax: float
    ymax: float

    def area(self) -> float:
        return max(0.0, self.xmax - self.xmin) * max(0.0, self.ymax - self.ymin)

    def intersection(self, other: "Box") -> float:
        width = min(self.xmax, other.xmax) - max(self.xmin, other.xmin)
        height = min(self.ymax, other.ymax) - max(self.ymin, other.ymin)
        return max(0.0, width) * max(0.0, height)

    def iou(self, other: "Box") -> float:
        """Overlap measure: 1.0 = identical boxes, 0.0 = no overlap."""
        shared = self.intersection(other)
        union = self.area() + other.area() - shared
        return shared / union if union > 0 else 0.0

    def overlap_of_smaller(self, other: "Box") -> float:
        """Share of the smaller box that lies inside the other one (1.0 = fully inside)."""
        smaller = min(self.area(), other.area())
        return self.intersection(other) / smaller if smaller > 0 else 0.0


@dataclass
class Item:
    """One KKS tag frame found on the drawing."""

    id: int
    item_class: str  # "Control Valve" (KKS code AA...) or "Instrument DCS" (every other tag)
    box: Box  # around the whole tag frame, in pixels of the page image
    tag: str = ""  # the KKS text; OCR fills it when readable; the user can correct it
    confidence: float = 0.0  # the detector's confidence, 0..1


@dataclass
class FinalItem:
    """One item as approved by the user, ready for export.

    status is the final, user-confirmed status ("Include" or "Exclude").
    """

    item: Item
    status: str


@dataclass
class Settings:
    """Values from config/settings.toml."""

    # Turning an upload into page images
    pdf_dpi: int
    max_page_px: int
    # The tag detector
    weights: str
    confidence: float
    collect_confidence: float
    agnostic_nms: bool
    target_short_side: int
    tile_size: int
    tile_overlap: int
    merge_overlap: float
    edge_px: float
    batch_size: int
    # Reading the KKS text inside each tag
    ocr_enabled: bool
    ocr_padding: float
    ocr_min_height: int
    ocr_max_height: int
    # Marks on the exported PDF
    class_colours: dict[str, tuple[float, float, float]]
    default_colour: tuple[float, float, float]
    mark_width_pt: float
    mark_padding_px: float


@dataclass
class ReadResult:
    """The outcome of reading one page."""

    items: list[Item]
    seconds: float = 0.0
