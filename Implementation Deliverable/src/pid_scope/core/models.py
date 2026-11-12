"""Data shapes used by every step of the pipeline.

Keeping them in one place means each step agrees on what an "item" or a
"box" is, and the steps can be read without guessing the data layout.
"""

from dataclasses import dataclass, field

from PIL import Image

# The symbol classes the model is asked to use. They match the classes in the
# public answer-key files, so results can be compared one to one.
ITEM_CLASSES = ("valve", "instrumentation", "pump", "tank", "general", "inlet/outlet")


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

    def shifted(self, dx: float, dy: float) -> "Box":
        return Box(self.xmin + dx, self.ymin + dy, self.xmax + dx, self.ymax + dy)

    def scaled(self, factor: float) -> "Box":
        return Box(self.xmin * factor, self.ymin * factor, self.xmax * factor, self.ymax * factor)


@dataclass
class Item:
    """One symbol found on the drawing."""

    id: int
    item_class: str
    box: Box
    tag: str = ""
    # Set when the model also read this same symbol as another class and the
    # tag could not tell which reading is right (see remove_duplicates.py).
    other_class: str = ""


@dataclass(frozen=True)
class Decision:
    """The criteria result for one item: a suggested status the user can change.

    rule_ids name the rules in equipment_selection_criteria_final.md that gave
    the status, so the reason on screen and in the export can be traced back.
    """

    status: str  # "Include", "Exclude" or "Review"
    rule_ids: tuple[str, ...]
    reason: str
    kind: str = ""  # kind inside the class, from the tag prefix (e.g. "check_z")


@dataclass
class FinalItem:
    """One item as approved by the user, ready for export.

    status is the final, user-confirmed status ("Include" or "Exclude").
    kind is the kind inside the class (e.g. "check_z"), if known.
    """

    item: Item
    status: str
    kind: str = ""


@dataclass
class Tile:
    """A piece of the page sent to the model on its own.

    The offsets say where the tile's top-left corner sits on the page, so boxes
    found in the tile can be moved back to page positions.
    """

    image: Image.Image
    x_offset: int
    y_offset: int


@dataclass
class ModelSpec:
    """One model as configured in config/models.toml."""

    name: str
    openrouter_id: str
    box_format: str
    reasoning: dict | None = None
    # Ask the provider for a fixed JSON reply shape. Off for models where it
    # blocks thinking (found with Claude on OpenRouter).
    structured_output: bool = True


@dataclass
class Settings:
    """Values from config/settings.toml."""

    image_scale: float
    tile_size: int
    tile_overlap: int
    pdf_dpi: int
    max_parallel_calls: int
    request_timeout_seconds: float
    max_output_tokens: int
    merge_iou: float
    mark_colour: tuple[float, float, float]
    mark_width_pt: float
    mark_padding_px: float


@dataclass
class CallStats:
    """What one model call cost and how long it took."""

    model: str
    seconds: float
    input_tokens: int = 0
    output_tokens: int = 0
    cost_usd: float = 0.0
    provider: str = ""
    error: str = ""


@dataclass
class ReadResult:
    """The outcome of reading one page."""

    items: list[Item]
    calls: list[CallStats] = field(default_factory=list)
    seconds: float = 0.0
    decisions: dict[int, Decision] = field(default_factory=dict)  # item id -> criteria result

    @property
    def cost_usd(self) -> float:
        return sum(call.cost_usd for call in self.calls)

    @property
    def failed_calls(self) -> int:
        return sum(1 for call in self.calls if call.error)
