# RFDB Curator — Data Model Contract

What a SHACL schema must provide for this application to run on it. The record
types, fields, vocabularies and modelling choices all come from the loaded
schema. This page lists only what the application itself relies on.

The schema this repository ships is the rfdb model, maintained upstream in
[rfdb-schema](https://github.com/VIASystemsLab/rfdb-schema). Its general
modelling rules are in upstream's
[application-rules.md](https://github.com/VIASystemsLab/rfdb-schema/blob/v3.0.0/docs/application-rules.md)
and are not repeated here: model alignment, explicit `@type`, literal, language
and date policies, IRI rules, and naming across layers. For how shapes become
forms and how validation runs, see [architecture.md](architecture.md).

---

## The loaded schema is the source of truth

Both services parse the schema at `SCHEMA_PATH` at startup. Forms, validation,
autocomplete, the record-type list and export are all derived from it, so a
field or a prefix is defined there and nowhere else.

This repository's [`schema/rfdb_schema.ttl`](../schema/rfdb_schema.ttl) is a copy of a
tagged upstream release, recorded in [`schema/README.md`](../schema/README.md).
It changes only by copying a newer release; a model change goes upstream. To run
another model, point `SCHEMA_PATH` at it (see [custom-schema.md](custom-schema.md)).

---

## Designed around WEMI

The editor is designed around a layered Work → Expression → Manifestation →
Item model. Links point from child to parent, so parents are created before
children: a child's form needs an existing parent to reference.

The code does not enforce this. No service reads an LRMoo term, and a schema
with another structure works. The one place that assumes it is the Welcome
guide's text in the curator frontend.

---

## Standalone entities and helper nodes

The role of each shape is derived from the schema, never from its name:

- **Standalone entity**: a shape with an `rdfs:label` property, its own or
  inherited (see below). It has its own
  identity, is listed, searched and created as a top-level record.
- **Helper/bridge node**: a shape without one. It exists only inline in its
  parent (for example an agent-role node binding a person to a role), and the
  editor blocks editing it on its own. It belongs to that one record: a save may
  not cite another record's helper node, and deleting the record deletes its
  helper nodes.

See [architecture.md](architecture.md#helperbridge-shape-classification) for how
this drives the UI.

**Inherited fields.** A `sh:node` on the NodeShape itself names a shape whose
fields this shape also has, followed transitively, parent fields first. A
`sh:node` inside a property shape names the linked record's form and adds no
field. A cycle of shape-level `sh:node` stops the schema from loading. The
target class and the shape's own `sh:class` are never inherited.

---

## Class-targeted shapes need explicit `@type`

Shapes select their nodes with `sh:targetClass`, so a node is validated only if
it declares the class. The editor writes `@type` on every node it creates,
bridge nodes included. Data loaded from elsewhere must do the same, or its
constraints are silently skipped. The validation-graph merge that lets a record
validate against existing related records is in
[architecture.md](architecture.md).

---

## Shape constraints the editor understands

Each property shape becomes one form field, and its constraints choose the widget: choice
lists, language-tagged text, dates with a precision, numbers, links to other records,
nested editors, file uploads, fixed values, and a type selector from a shape-level
`sh:xone` or `sh:or` of classes. The full mapping, and what the editor does with input
before saving, are in [editor.md](editor.md).

---

## Identifiers

- The curator backend names every new node. A new record is sent without
  `@id`, a new helper node as a blank node; both become
  `<DATA_BASE_URI><ShapeName>_<12 hex>`, for example `…/data/Place_4f3a9d12c07e`
  or `…/data/AgentRole_4f3a9d12c07e`, checked unused before they are written.
  A save with `@id` updates that record, which must exist.
- Helper nodes are named nodes, not blank nodes, so an edit to one keeps its IRI.
- Shapes are looked up under `SCHEMA_BASE_URI`.
- Existing IRIs are never changed. An IRI that is not `http(s)` or contains
  characters unsafe in SPARQL is rejected before it is stored.

Both base IRIs are settings; [custom-schema.md](custom-schema.md) explains them.

---

## Vocabularies the application relies on

- **Structural:** `rdf`, `rdfs`, `owl`, `xsd`, `sh`. `rdfs:label` marks
  standalone entities and supplies record labels.
- **File uploads:** `schema:` (see below).
- **Long text:** whatever the `LONG_TEXT_PREDICATES` setting lists (see above).
- **External identifiers:** whatever the `EXTERNAL_ID_LINKS` setting maps (see
  above).
- **Other names in search:** whatever the `SEARCH_LABEL_PREDICATES` setting lists
  (default `skos:altLabel`).

No other ontology term is read by name. Everything else comes from the schema.

---

## Controlled vocabularies and reference data

Some records are reference data, browsed and selected rather than authored. They
are ordinary shapes whose records are seeded from the files in `VOCAB_PATH`.
`READ_ONLY_SHAPES` lists the shapes whose records cannot be created, edited or
deleted. Seeding and reset are in the
[deployment guide](deployment.md#data-seeding).

---

## Digital documents

Uploads need one shape targeting `schema:DigitalDocument`, under any name, linked
by `sh:node` from each class that takes uploads. Several such links, or several
upload shapes, are fine. The upload endpoint fills in `schema:name`,
`schema:encodingFormat`, `schema:contentUrl`, `schema:contentSize`,
`schema:sha256` and `schema:numberOfPages`. Without such a shape, uploads are
off, and the cleanup script refuses to run if file nodes or stored files exist.

---

## Schema metadata

- **Prefixes:** every prefix the schema and the data files use is declared with
  `sh:declare`. The services read their CURIE map from those declarations only.
- **Version:** `owl:versionInfo` on the schema states its release. The services
  log it at startup and serve it on `GET /api/v1/dataexplorer/meta/schema`.

---

## The schema this repository runs

The rfdb schema, at the release recorded in
[`schema/README.md`](../schema/README.md). It reuses these vocabularies:

| Prefix | Role in the rfdb model |
|---|---|
| `lrmoo:` | The Work / Expression / Manifestation / Item spine and its links. |
| `cidoc:` | Cultural-heritage relations LRMoo does not cover: subjects, custody, performance evidence. |
| `core:` | Polifonia Core: people, roles, places, organizations, and the agent-role bridge. |
| `source:` | Polifonia Source: a physical or documentary copy held by an institution. |
| `mm:` | Polifonia Music Meta: the musical work type. |
| `dcterms:` | Dates, languages, identifiers, and digital-copy contributors. |
| `prism:` | Publication dates. |
| `foaf:` | Donor and provenance agents, kept apart from creative agents. |
| `schema:` | Digital-copy metadata. |
| `skos:` | Preferred and alternate labels. |

Its modelling decisions and their rationale are in upstream's
[data-model.md](https://github.com/VIASystemsLab/rfdb-schema/blob/v3.0.0/docs/data-model.md),
and its external identifiers (VIAF, RISM) in
[external-identifiers.md](https://github.com/VIASystemsLab/rfdb-schema/blob/v3.0.0/docs/external-identifiers.md).
