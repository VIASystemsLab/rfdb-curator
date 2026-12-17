"""A property shape with ``sh:hasValue`` is a fixed value, written on every record."""

from __future__ import annotations

from pathlib import Path

from rfdb_core.schema_extractor import SchemaExtractor

_HEADER = """
@prefix sh: <http://www.w3.org/ns/shacl#> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .
@prefix ex: <http://example.org/> .
@prefix skos: <http://www.w3.org/2004/02/skos/core#> .
"""


def _fields(tmp_path: Path, body: str) -> dict[str, dict]:
    schema = tmp_path / "schema.ttl"
    schema.write_text(_HEADER + body, encoding="utf-8")
    shape = SchemaExtractor(str(schema)).get_shape("http://example.org/S")
    return {f["pathUri"]: f for f in shape["properties"]}


def test_iri_has_value_is_a_fixed_field(tmp_path: Path) -> None:
    """sh:hasValue with an IRI gives type 'fixed' and the IRI as a JSON-LD @id."""
    body = """
ex:S a sh:NodeShape ; sh:targetClass ex:Subject ;
  sh:property [ sh:path skos:inScheme ; sh:hasValue ex:SubjectScheme ; sh:minCount 1 ] .
"""
    field = _fields(tmp_path, body)["http://www.w3.org/2004/02/skos/core#inScheme"]
    assert field["type"] == "fixed"
    assert field["fixedValue"] == {"@id": "http://example.org/SubjectScheme"}


def test_literal_has_value_keeps_its_datatype(tmp_path: Path) -> None:
    """A typed literal keeps its datatype; a plain string carries only @value."""
    body = """
ex:S a sh:NodeShape ; sh:targetClass ex:Doc ;
  sh:property [ sh:path ex:format ; sh:hasValue "application/pdf" ] ;
  sh:property [ sh:path ex:pages ; sh:hasValue "1"^^xsd:integer ] .
"""
    fields = _fields(tmp_path, body)
    assert fields["http://example.org/format"]["fixedValue"] == {"@value": "application/pdf"}
    pages = fields["http://example.org/pages"]["fixedValue"]
    assert pages["@value"] == "1"
    assert pages["@type"].endswith("integer")


def test_field_without_has_value_is_not_fixed(tmp_path: Path) -> None:
    """An ordinary field keeps its type and has no fixed value."""
    body = """
ex:S a sh:NodeShape ; sh:targetClass ex:Thing ;
  sh:property [ sh:path ex:note ; sh:datatype xsd:string ] .
"""
    field = _fields(tmp_path, body)["http://example.org/note"]
    assert field["type"] == "text"
    assert field["fixedValue"] is None
