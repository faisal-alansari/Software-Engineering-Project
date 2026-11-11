"""Find connections by following the drawn lines with code (no AI).

Works on clean drawings where pipes and signal lines are horizontal and
vertical dark strokes. The steps:

1. Ink: dark pixels are ink, light pixels are paper.
2. Symbols: the known symbol boxes are painted out, so every line now ends
   at the edge of a symbol box.
3. Line pieces: keep only long horizontal runs and long vertical runs of
   ink. Short marks (most letters of the tag text) disappear.
4. Joints between pieces:
   - a horizontal and a vertical piece that meet at a corner or a T are
     joined (pipes connected);
   - pieces that cross like a "+" are NOT joined (two pipes passing over
     each other);
   - pieces in one straight row with a small gap are joined (a dashed
     line), unless a symbol sits in the gap.
5. Networks: joined pieces form one line network. The symbols touched by
   the ends of its pieces are connected to each other.

Diagonal lines and curves are not followed.
"""

from bisect import bisect_left, bisect_right
from dataclasses import dataclass

import numpy as np
from PIL import Image
from scipy import ndimage

from pid_scope.core.models import Item


@dataclass
class TraceSettings:
    """All measured in pixels of the original drawing."""

    ink_threshold: int = 128      # grey value below this is ink
    min_piece_length: int = 12    # shorter runs are treated as text, not line (dashes are ~15 px)
    dash_gap: int = 14            # largest gap between dashes still joined (gaps are ~8-10 px)
    touch_distance: int = 8       # a line end this close to a symbol box touches it
    crossing_margin: int = 6      # how far past each other two pieces must reach to be a "+" crossing
    row_tolerance: int = 3        # pieces this close in height/position count as one straight row


@dataclass
class Piece:
    """One straight horizontal or vertical stretch of line."""

    horizontal: bool
    position: float  # y of a horizontal piece, x of a vertical piece
    start: int       # left end (horizontal) or top end (vertical)
    end: int


def trace_connections(page: Image.Image, items: list[Item],
                      settings: TraceSettings = TraceSettings()) -> list[set[int]]:
    """Return the line networks as sets of item ids (only networks touching 2+ symbols)."""
    ink = np.asarray(page.convert("L")) < settings.ink_threshold
    boxes = np.array([[i.box.xmin, i.box.ymin, i.box.xmax, i.box.ymax] for i in items], dtype=float)
    ids = np.array([i.id for i in items])

    # Step 2: paint the symbols out.
    for xmin, ymin, xmax, ymax in boxes.astype(int):
        ink[max(0, ymin - 1):ymax + 2, max(0, xmin - 1):xmax + 2] = False

    # Step 3: long horizontal and vertical runs only.
    pieces = (_pieces(ink, horizontal=True, settings=settings)
              + _pieces(ink, horizontal=False, settings=settings))

    # Steps 4-5: join pieces, then collect symbols per network.
    groups = _UnionFind(len(pieces))
    _join_corners_and_tees(pieces, groups, settings)
    _join_dashes(pieces, groups, boxes, settings)

    touched: dict[int, set[int]] = {}
    for index, piece in enumerate(pieces):
        for item_id in _symbols_at_ends(piece, boxes, ids, settings):
            touched.setdefault(groups.find(index), set()).add(int(item_id))
    return [members for members in touched.values() if len(members) >= 2]


def networks_to_pairs(networks: list[set[int]]) -> list[tuple[int, int]]:
    """Every two symbols on the same network are connected (smaller id first)."""
    pairs = set()
    for network in networks:
        members = sorted(network)
        for i, a in enumerate(members):
            for b in members[i + 1:]:
                pairs.add((a, b))
    return sorted(pairs)


def _pieces(ink: np.ndarray, horizontal: bool, settings: TraceSettings) -> list[Piece]:
    length = settings.min_piece_length
    shape = (1, length) if horizontal else (length, 1)
    runs = ndimage.binary_opening(ink, structure=np.ones(shape, dtype=bool))
    labels, _ = ndimage.label(runs)
    pieces = []
    for rows, cols in ndimage.find_objects(labels):
        if horizontal:
            pieces.append(Piece(True, (rows.start + rows.stop - 1) / 2, cols.start, cols.stop - 1))
        else:
            pieces.append(Piece(False, (cols.start + cols.stop - 1) / 2, rows.start, rows.stop - 1))
    return pieces


def _join_corners_and_tees(pieces: list[Piece], groups: "_UnionFind", settings: TraceSettings) -> None:
    """Join each horizontal piece to each vertical piece it meets, except at '+' crossings."""
    tol, margin = settings.row_tolerance, settings.crossing_margin
    h_index = [i for i, p in enumerate(pieces) if p.horizontal]
    if not h_index:
        return
    h_y = np.array([pieces[i].position for i in h_index])
    h_x0 = np.array([pieces[i].start for i in h_index])
    h_x1 = np.array([pieces[i].end for i in h_index])

    for v_i, v in enumerate(pieces):
        if v.horizontal:
            continue
        x = v.position
        meets = ((h_x0 - tol <= x) & (x <= h_x1 + tol) & (v.start - tol <= h_y) & (h_y <= v.end + tol))
        for k in np.nonzero(meets)[0]:
            # A "+" crossing: each piece reaches clearly past the other on both sides.
            through_h = h_x0[k] + margin < x < h_x1[k] - margin
            through_v = v.start + margin < h_y[k] < v.end - margin
            if not (through_h and through_v):
                groups.union(v_i, h_index[k])


def _join_dashes(pieces: list[Piece], groups: "_UnionFind", boxes: np.ndarray,
                 settings: TraceSettings) -> None:
    """Join pieces lying in one straight row with a small gap, unless a symbol fills the gap."""
    tol = settings.row_tolerance
    for horizontal in (True, False):
        indexed = sorted((p.position, i) for i, p in enumerate(pieces) if p.horizontal == horizontal)
        positions = [pos for pos, _ in indexed]
        for a_pos, a in indexed:
            pa = pieces[a]
            # Only look at pieces in (nearly) the same row.
            lo, hi = bisect_left(positions, a_pos - tol), bisect_right(positions, a_pos + tol)
            for _, b in indexed[lo:hi]:
                gap = pieces[b].start - pa.end
                if 0 < gap <= settings.dash_gap and not _symbol_in_gap(pa, pieces[b].start, horizontal, boxes):
                    groups.union(a, b)


def _symbol_in_gap(piece: Piece, gap_end: int, horizontal: bool, boxes: np.ndarray) -> bool:
    lo, hi, at = piece.end, gap_end, piece.position
    if horizontal:
        hit = (boxes[:, 0] <= hi) & (boxes[:, 2] >= lo) & (boxes[:, 1] <= at) & (boxes[:, 3] >= at)
    else:
        hit = (boxes[:, 1] <= hi) & (boxes[:, 3] >= lo) & (boxes[:, 0] <= at) & (boxes[:, 2] >= at)
    return bool(hit.any())


def _symbols_at_ends(piece: Piece, boxes: np.ndarray, ids: np.ndarray, settings: TraceSettings) -> set[int]:
    """Symbols touched by the two ends of a piece.

    An end touches a symbol that is very close in any direction, or a little
    further away straight ahead. The longer reach straight ahead covers a
    dashed line whose last dash, cut by the symbol box, was too short to keep.
    """
    near, ahead, side = settings.touch_distance, settings.dash_gap + settings.min_piece_length, settings.row_tolerance
    found = set()
    at, start, end = piece.position, piece.start, piece.end
    if piece.horizontal:
        x0, y0, x1, y1 = boxes[:, 0], boxes[:, 1], boxes[:, 2], boxes[:, 3]
    else:  # same logic with x and y swapped
        x0, y0, x1, y1 = boxes[:, 1], boxes[:, 0], boxes[:, 3], boxes[:, 2]
    in_line = (y0 - side <= at) & (at <= y1 + side)
    for tip, forward in ((start, -1), (end, +1)):
        close = (x0 - near <= tip) & (tip <= x1 + near) & (y0 - near <= at) & (at <= y1 + near)
        if forward > 0:
            straight = in_line & (x0 >= tip) & (x0 - tip <= ahead)
        else:
            straight = in_line & (x1 <= tip) & (tip - x1 <= ahead)
        found.update(ids[close | straight].tolist())
    return found


class _UnionFind:
    """Keeps track of which pieces have been joined into the same network."""

    def __init__(self, size: int):
        self.parent = list(range(size))

    def find(self, i: int) -> int:
        while self.parent[i] != i:
            self.parent[i] = self.parent[self.parent[i]]
            i = self.parent[i]
        return i

    def union(self, a: int, b: int) -> None:
        self.parent[self.find(a)] = self.find(b)
