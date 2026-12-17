"""A node-level ``sh:node`` makes the named shape's fields the shape's own."""

from __future__ import annotations

from pathlib import Path

import pytest

from rfdb_core.schema_extractor import SchemaExtractor

EX = "http://example.org/"
LABEL = "http://www.w3.org/2000/01/rdf-schema#label"

_HEADER = """
@prefix sh: <http://www.w3.org/ns/shacl#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix ex: <http://example.org/> .

ex:ParentShape a sh:NodeShape ;
  sh:targetClass ex:Parent ;
  sh:property [ sh:path rdfs:label ; sh:minCount 1 ; sh:maxCount 1 ] .
"""

_CHILD = """
ex:ChildShape a sh:NodeShape ;
  sh:targetClass ex:Child ;
  sh:class ex:Parent ;
  sh:node ex:ParentShape .
"""


def _extractor(tmp_path: Path, body: str) -> SchemaExtractor:
    schema = tmp_path / "schema.ttl"
    schema.write_text(_HEADER + body, encoding="utf-8")
    return SchemaExtractor(str(schema))


def _paths(shape: dict) -> list[str]:
    return [p["pathUri"] for p in shape["properties"]]


def test_child_inherits_parent_fields_and_role(tmp_path: Path) -> None:
    """The child gets the parent's label field, so it is standalone; its own class stays."""
    child = _extractor(tmp_path, _CHILD).get_shape("http://example.org/ChildShape")
    assert _paths(child) == [LABEL]
    assert child["shapeRole"] == "standalone-entity"
    assert child["targetClassUri"] == EX + "Child"
    assert child["additionalTypes"] == [EX + "Parent"]


def test_two_level_chain_merges_both_levels_parent_first(tmp_path: Path) -> None:
    """A grandchild gets the parent's fields, then the child's, then its own."""
    body = """
ex:ChildShape a sh:NodeShape ;
  sh:node ex:ParentShape ;
  sh:property [ sh:path ex:childField ] .
ex:GrandchildShape a sh:NodeShape ;
  sh:targetClass ex:Grandchild ;
  sh:node ex:ChildShape ;
  sh:property [ sh:path ex:ownField ] .
"""
    shape = _extractor(tmp_path, body).get_shape("http://example.org/GrandchildShape")
    assert _paths(shape) == [LABEL, EX + "childField", EX + "ownField"]
    assert shape["shapeRole"] == "standalone-entity"


def test_property_level_node_adds_no_field(tmp_path: Path) -> None:
    """An sh:node inside a property shape names the linked form, not inherited fields."""
    body = """
ex:LinkShape a sh:NodeShape ;
  sh:property [ sh:path ex:parent ; sh:node ex:ParentShape ] .
"""
    shape = _extractor(tmp_path, body).get_shape("http://example.org/LinkShape")
    assert _paths(shape) == [EX + "parent"]
    assert shape["shapeRole"] == "helper-bridge"


def test_cycle_is_rejected(tmp_path: Path) -> None:
    """Node-level sh:node links that loop back fail when the schema loads."""
    body = """
ex:AShape a sh:NodeShape ; sh:node ex:BShape .
ex:BShape a sh:NodeShape ; sh:node ex:AShape .
"""
    with pytest.raises(ValueError, match="Cycle"):
        _extractor(tmp_path, body)
