"""Offline tests for reading the answer key and scoring results."""

from evaluation.answer_key import load_answer_key
from evaluation.metrics import count_page, rates
from pid_scope.core.models import Box, Item

GRAPHML = """<?xml version='1.0' encoding='utf-8'?>
<graphml xmlns="http://graphml.graphdrawing.org/xmlns">
  <key id="d0" for="node" attr.name="label" attr.type="string" />
  <key id="d1" for="node" attr.name="xmin" attr.type="long" />
  <key id="d2" for="node" attr.name="ymin" attr.type="long" />
  <key id="d3" for="node" attr.name="xmax" attr.type="long" />
  <key id="d4" for="node" attr.name="ymax" attr.type="long" />
  <graph edgedefault="undirected">
    {nodes}
    <edge source="valve1" target="connector1" />
    <edge source="connector1" target="crossing1" />
    <edge source="crossing1" target="pump1" />
    <edge source="pump1" target="tank1" />
  </graph>
</graphml>"""


def node(node_id, label, x1, y1, x2, y2):
    return (f'<node id="{node_id}"><data key="d0">{label}</data><data key="d1">{x1}</data>'
            f'<data key="d2">{y1}</data><data key="d3">{x2}</data><data key="d4">{y2}</data></node>')


def write_key(tmp_path):
    nodes = "".join([
        node("valve1", "valve", 0, 0, 10, 10),
        node("connector1", "connector", 20, 5, 21, 6),
        node("crossing1", "crossing", 40, 5, 41, 6),
        node("pump1", "pump", 50, 0, 70, 20),
        node("tank1", "tank", 100, 0, 150, 50),
        node("background1", "background", 0, 0, 1000, 1000),
    ])
    path = tmp_path / "page.graphml"
    path.write_text(GRAPHML.replace("{nodes}", nodes))
    return load_answer_key(path)


def test_connections_pass_through_helper_points_only(tmp_path):
    key = write_key(tmp_path)
    assert {s.node_id for s in key.symbols} == {"valve1", "pump1", "tank1"}
    assert key.connections == {frozenset(("valve1", "pump1")), frozenset(("pump1", "tank1"))}


def test_four_way_crossing_does_not_join_the_two_pipes(tmp_path):
    # A horizontal pipe (valve - pump) crosses a vertical pipe (tank - general).
    nodes = "".join([
        node("valve1", "valve", 0, 95, 10, 105),
        node("pump1", "pump", 190, 90, 210, 110),
        node("tank1", "tank", 90, 0, 110, 10),
        node("general1", "general", 95, 190, 105, 200),
        node("crossing1", "crossing", 99, 99, 101, 101),
    ])
    edges = "".join(f'<edge source="crossing1" target="{n}" />' for n in ("valve1", "pump1", "tank1", "general1"))
    text = GRAPHML.replace("{nodes}", nodes)
    text = text[:text.index("<edge")] + edges + "</graph></graphml>"
    path = tmp_path / "cross.graphml"
    path.write_text(text)
    key = load_answer_key(path)
    assert key.connections == {frozenset(("valve1", "pump1")), frozenset(("tank1", "general1"))}


def test_scores_for_partly_correct_result(tmp_path):
    key = write_key(tmp_path)
    found = [
        Item(1, "valve", Box(0, 0, 10, 10)),        # correct
        Item(2, "valve", Box(50, 0, 70, 20)),       # right place, wrong class (it is a pump)
        Item(3, "tank", Box(500, 500, 520, 520)),   # nothing there
    ]
    r = rates(count_page(found, [(1, 2), (2, 3)], key))
    assert r["symbol_recall"] == 2 / 3
    assert r["symbol_precision"] == 2 / 3
    assert r["class_accuracy"] == 1 / 2
    assert r["connection_recall"] == 1 / 2
    assert r["connection_precision"] == 1 / 2
    assert r["recall_tank"] == 0.0
