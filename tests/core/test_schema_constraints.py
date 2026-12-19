"""Schema and form metadata coverage for editor-facing RDF constraints."""

from __future__ import annotations

from pathlib import Path

import pytest
from pyshacl import validate
from rdflib import Graph

from rfdb_core.schema_extractor import SchemaExtractor

ROOT = Path(__file__).resolve().parents[2]
SCHEMA_PATH = ROOT / "schema" / "rfdb_schema.ttl"


def _assert_conforms(data_graph: Graph) -> None:
    """Assert that a graph conforms to the project SHACL schema."""
    schema_graph = Graph().parse(str(SCHEMA_PATH), format="turtle")
    conforms, _, report_text = validate(
        data_graph=data_graph,
        shacl_graph=schema_graph,
        inference="rdfs",
        advanced=True,
        abort_on_first=False,
    )
    assert conforms, report_text


def _schema_field(shape_id: str, path: str) -> dict:
    """Return the extracted field descriptor for a shape path."""
    extractor = SchemaExtractor(str(SCHEMA_PATH))
    shape = extractor.get_shape(shape_id)
    assert shape is not None
    field = next((prop for prop in shape["properties"] if prop["path"] == path), None)
    assert field is not None
    return field


@pytest.mark.parametrize(
    "shape_id",
    [
        "https://rosfeatr.eu/rdf/schema/PlaceShape",
        "https://rosfeatr.eu/rdf/schema/MusicalWorkShape",
        "https://rosfeatr.eu/rdf/schema/PersonShape",
        "https://rosfeatr.eu/rdf/schema/HoldingOrganizationShape",
    ],
)
def test_owl_same_as_allows_multiple_values(shape_id: str) -> None:
    """owl:sameAs is unbounded for external authority fields."""
    field = _schema_field(shape_id, "owl:sameAs")

    assert field["maxCount"] is None
    assert field["nodeKind"] == "sh:IRI"
    assert field["type"] == "uri"


def test_place_plain_label_with_multiple_same_as_conforms() -> None:
    """A place accepts an untranslated label and multiple external authorities."""
    data_graph = Graph()
    data_graph.parse(
        data="""
@prefix core: <https://w3id.org/polifonia/ontology/core/> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix rfdb: <https://rosfeatr.eu/rdf/data/> .

rfdb:TestPlace
  a core:Place, core:City ;
  rdfs:label "Test Place" ;
  owl:sameAs <https://example.org/place/1>, <https://example.org/place/2> .
""",
        format="turtle",
    )

    _assert_conforms(data_graph)


def test_manifestation_plain_comment_conforms() -> None:
    """A manifestation accepts an untranslated rdfs:comment literal."""
    data_graph = Graph()
    data_graph.parse(
        data="""
@prefix cidoc: <http://www.cidoc-crm.org/cidoc-crm/> .
@prefix lrmoo: <http://iflastandards.info/ns/lrm/lrmoo/> .
@prefix mm:    <https://w3id.org/polifonia/ontology/music-meta/> .
@prefix rdfs:  <http://www.w3.org/2000/01/rdf-schema#> .
@prefix rfdb:  <https://rosfeatr.eu/rdf/data/> .

rfdb:TestManifestation
  a lrmoo:F3_Manifestation ;
  rdfs:label "Test Manifestation"@en ;
  rdfs:comment "Generic comment" ;
  lrmoo:R4_embodies rfdb:TestExpression .

rfdb:TestExpression
  a lrmoo:F2_Expression ;
  rdfs:label "Test Expression"@en ;
  cidoc:P148i_is_component_of rfdb:TestWork .

rfdb:TestWork
  a mm:MusicEntity, lrmoo:F1_Work ;
  rdfs:label "Test Work"@en .
""",
        format="turtle",
    )

    _assert_conforms(data_graph)


def test_label_field_is_language_capable_with_string_option() -> None:
    """Label fields remain language-capable while accepting plain strings."""
    field = _schema_field("https://rosfeatr.eu/rdf/schema/PlaceShape", "rdfs:label")

    assert field["type"] == "lang-string"
    assert field["datatypeOptions"] == ["rdf:langString", "xsd:string"]


def test_language_shape_exists_with_correct_target_class() -> None:
    """rfdbs:LanguageShape exists and targets dcterms:LinguisticSystem."""
    from rdflib import URIRef
    from rdflib.namespace import SH

    schema = Graph().parse(str(SCHEMA_PATH), format="turtle")
    shape_uri = URIRef("https://rosfeatr.eu/rdf/schema/LanguageShape")
    target = schema.value(shape_uri, SH.targetClass)
    assert target == URIRef("http://purl.org/dc/terms/LinguisticSystem"), (
        f"Expected dcterms:LinguisticSystem, got {target}"
    )


def test_source_shape_language_field_is_entity_search() -> None:
    """dcterms:language in SourceShape resolves to entity-search with correct class."""
    field = _schema_field("https://rosfeatr.eu/rdf/schema/SourceShape", "dcterms:language")
    assert field["type"] == "entity-search", f"Expected entity-search, got {field['type']}"
    assert field["nodeClass"] == "dcterms:LinguisticSystem", (
        f"Expected dcterms:LinguisticSystem, got {field['nodeClass']}"
    )
    assert field["nestedShape"] == "https://rosfeatr.eu/rdf/schema/LanguageShape", (
        f"Expected rfdbs:LanguageShape, got {field['nestedShape']}"
    )


def test_donor_shape_exposes_type_options() -> None:
    """DonorShape's shape-level sh:xone/sh:class alternation surfaces as typeOptions.

    DonorShape targets foaf:Agent but every focus node must also satisfy
    `sh:xone ( [sh:class foaf:Person] [sh:class foaf:Organization] )`. targetClass
    alone can never satisfy that, so the extractor exposes the alternatives as
    typeOptions for the frontend to offer as a "which concrete type?" selector.
    """
    extractor = SchemaExtractor(str(SCHEMA_PATH))
    shape = extractor.get_shape("https://rosfeatr.eu/rdf/schema/DonorShape")
    assert shape is not None
    assert shape["targetClass"] == "foaf:Agent"
    assert shape["typeOptions"] == [
        {"value": "foaf:Person", "label": "Person"},
        {"value": "foaf:Organization", "label": "Organization"},
    ]


def test_type_options_only_on_donor_and_place() -> None:
    """Only the shapes with a shape-level sh:class alternation get typeOptions.

    Every other sh:or in rfdb_schema.ttl is a property-level datatype
    alternation (e.g. rdf:langString | xsd:string), not a shape-level sh:class
    alternation. Only a clean sh:class-only alternation populates typeOptions.
    """
    extractor = SchemaExtractor(str(SCHEMA_PATH))
    shapes_with_options = [
        shape["id"] for shape in extractor.get_all_shapes() if shape["typeOptions"]
    ]
    assert sorted(shapes_with_options) == [
        "https://rosfeatr.eu/rdf/schema/DonorShape",
        "https://rosfeatr.eu/rdf/schema/PlaceShape",
    ]


def test_place_offers_seven_labelled_levels() -> None:
    """PlaceShape's sh:xone offers its seven levels, each labelled from its branch."""
    shape = SchemaExtractor(str(SCHEMA_PATH)).get_shape("https://rosfeatr.eu/rdf/schema/PlaceShape")
    options = shape["typeOptions"]
    assert len(options) == 7
    assert {"value": "core:City", "label": "City"} in options
    assert all(o["label"] != o["value"] for o in options), "every level has a branch label"


@pytest.mark.parametrize(
    ("shape_name", "scheme"),
    [
        ("SubjectShape", "rfdb:SubjectScheme"),
        ("RoleShape", "rfdb:RoleTypeScheme"),
        ("SourceTypeShape", "rfdb:DocumentTypeScheme"),
    ],
)
def test_concept_shapes_state_concept_and_fixed_scheme(shape_name: str, scheme: str) -> None:
    """Subject, Role and Source Type carry skos:Concept and a fixed skos:inScheme.

    The form writes both from the shape alone: skos:Concept as an additional type,
    the scheme as a read-only fixed value.
    """
    shape = SchemaExtractor(str(SCHEMA_PATH)).get_shape(
        f"https://rosfeatr.eu/rdf/schema/{shape_name}"
    )
    assert "skos:Concept" in shape["additionalTypes"]
    in_scheme = next(p for p in shape["properties"] if p["path"] == "skos:inScheme")
    assert in_scheme["type"] == "fixed"
    assert in_scheme["fixedValue"] == {"@id": scheme}
