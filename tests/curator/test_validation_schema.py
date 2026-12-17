"""Saves are validated against a schema file of the same release as the forms' one."""

from __future__ import annotations

from pathlib import Path

from rdflib import Graph

from core.shacl_validator import ShaclValidator, schema_identity

ROOT = Path(__file__).resolve().parents[2]
SCHEMA_PATH = ROOT / "schema" / "rfdb_schema.ttl"
VALIDATION_SCHEMA_PATH = ROOT / "schema" / "rfdb_schema_no_recursion.ttl"


def _graph(turtle: str) -> Graph:
    return Graph().parse(
        data="@prefix owl: <http://www.w3.org/2002/07/owl#> .\n"
        "@prefix ex: <http://example.org/> .\n" + turtle,
        format="turtle",
    )


def test_shipped_validation_copy_matches_the_schema() -> None:
    """The derived copy states the same ontology and version as the forms' schema."""
    form_identity = schema_identity(Graph().parse(SCHEMA_PATH, format="turtle"))
    assert ShaclValidator(str(VALIDATION_SCHEMA_PATH)).identity == form_identity
    assert form_identity[0] and form_identity[1], "the schema states its ontology and version"


def test_other_ontology_or_version_differs() -> None:
    """Another ontology IRI, or another release of the same one, is a mismatch."""
    base = schema_identity(_graph('ex:onto a owl:Ontology ; owl:versionInfo "1.0.0" .'))
    other_onto = schema_identity(_graph('ex:other a owl:Ontology ; owl:versionInfo "1.0.0" .'))
    other_version = schema_identity(_graph('ex:onto a owl:Ontology ; owl:versionInfo "1.1.0" .'))
    assert base != other_onto
    assert base != other_version
