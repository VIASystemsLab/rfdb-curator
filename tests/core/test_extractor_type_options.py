"""A shape-level ``sh:xone`` or ``sh:or`` of classes becomes a type choice."""

from __future__ import annotations

from pathlib import Path

from rfdb_core.schema_extractor import SchemaExtractor

_HEADER = """
@prefix sh: <http://www.w3.org/ns/shacl#> .
@prefix ex: <http://example.org/> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
"""


def _shape(tmp_path: Path, body: str) -> dict:
    schema = tmp_path / "schema.ttl"
    schema.write_text(_HEADER + body, encoding="utf-8")
    return SchemaExtractor(str(schema)).get_shape("http://example.org/S")


def _options(tmp_path: Path, body: str) -> list[str]:
    return [o["value"] for o in _shape(tmp_path, body)["typeOptions"]]


def test_xone_of_classes_is_a_type_choice(tmp_path: Path) -> None:
    """Each sh:xone branch with a single sh:class is one option, in list order."""
    body = """
ex:S a sh:NodeShape ; sh:targetClass ex:Place ;
  sh:xone ( [ sh:class ex:City ] [ sh:class ex:Site ] ) .
"""
    assert _options(tmp_path, body) == ["http://example.org/City", "http://example.org/Site"]


def test_or_of_classes_is_still_a_type_choice(tmp_path: Path) -> None:
    """A shape-level sh:or of classes keeps working as before."""
    body = """
ex:S a sh:NodeShape ; sh:targetClass ex:Agent ;
  sh:or ( [ sh:class ex:Person ] [ sh:class ex:Org ] ) .
"""
    assert _options(tmp_path, body) == ["http://example.org/Person", "http://example.org/Org"]


def test_branch_with_other_constraints_is_no_choice(tmp_path: Path) -> None:
    """A branch that constrains more than its class is not a plain type choice."""
    body = """
ex:S a sh:NodeShape ; sh:targetClass ex:Place ;
  sh:xone ( [ sh:class ex:City ] [ sh:class ex:Site ; sh:nodeKind sh:IRI ] ) .
"""
    assert _options(tmp_path, body) == []


def test_labelled_branches_are_still_a_type_choice(tmp_path: Path) -> None:
    """Annotations on a branch (rdfs:label, sh:name) do not stop it being a choice."""
    body = """
ex:S a sh:NodeShape ; sh:targetClass ex:Place ;
  sh:xone (
    [ sh:class ex:City ; rdfs:label "Città"@it, "City"@en ]
    [ sh:class ex:Site ; sh:name "Site" ]
  ) .
"""
    assert _options(tmp_path, body) == ["http://example.org/City", "http://example.org/Site"]


def test_option_label_is_english_then_any_then_the_class_name(tmp_path: Path) -> None:
    """The branch's English rdfs:label wins; else another; with none, the class's name."""
    body = """
ex:S a sh:NodeShape ; sh:targetClass ex:Place ;
  sh:xone (
    [ sh:class ex:City ; rdfs:label "Città"@it, "City"@en ]
    [ sh:class ex:Town ; rdfs:label "Paese"@it ]
    [ sh:class ex:Site ]
  ) .
"""
    labels = [o["label"] for o in _shape(tmp_path, body)["typeOptions"]]
    assert labels == ["City", "Paese", "http://example.org/Site"]
