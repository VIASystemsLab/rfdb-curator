# RFDB Curator — The editor: how a schema becomes forms

The curator editor (`curator-frontend/`) has no form written by hand. Every form is
generated from the loaded SHACL schema: one form per standalone shape, one field per
property shape. This document says what the generator reads, what it assumes, and what
it does with a curator's input before saving. Read it when you bring your own schema, or
when a field does not behave as you expect.

What a schema must provide to work at all (shape roles, identifiers, uploads) is the
data-model contract in [data-model.md](data-model.md). The settings a deployment changes
are in [custom-schema.md](custom-schema.md). How the backend extracts the schema is in
[architecture.md](architecture.md#shacl-extraction-details).

## From shape to form

Each property shape becomes one form field. The widget follows from its constraints,
checked in this order:

| Constraint | Widget |
|---|---|
| `sh:in` | choice list |
| `sh:datatype rdf:langString` | text with a language tag; a repeatable list when `sh:maxCount` is absent or above 1 |
| `sh:datatype` among `xsd:date`, `xsd:gYear`, `xsd:gYearMonth` (directly or in a datatype `sh:or`) | date with a chosen precision; `xsd:gYear` alone is a year input |
| `sh:datatype` `xsd:decimal`, `xsd:integer` or `xsd:int` | number |
| any other `sh:datatype` | text |
| `sh:node` pointing at a helper shape, or `sh:nodeKind sh:BlankNode` | inline nested editor |
| `sh:node` whose shape targets `schema:DigitalDocument` | file upload (see [data-model.md](data-model.md#digital-documents)) |
| `sh:class`, or `sh:node` pointing at a standalone shape | search over existing records |
| `sh:nodeKind sh:IRI` without a class | IRI input |
| `sh:hasValue` | fixed value: shown read-only and written on every save |

Other conventions:

- **Field names and help text.** `sh:name` gives the label and `sh:description` the help
  text shown under it, for a field and for a whole form: each English first, then
  untagged, then any language. `rdfs:comment` on a shape is never shown: it holds notes
  for modellers.
- **Type choice.** A shape-level `sh:xone` or `sh:or` whose branches are each one
  `sh:class` becomes a required type selector on the form (for example person or
  organization). The chosen class is written beside the target class. Annotations on a
  branch do not count; its `rdfs:label` is the option's label (English for now), else
  the class's prefixed name.
- **Language tags.** The tag is kept through JSON-LD and RDF export, and
  `sh:uniqueLang true` is enforced per language.
- **Long text.** SHACL has no long-text hint, so the predicates listed in the
  `LONG_TEXT_PREDICATES` setting get a multi-line input. Any other text field gets a
  single line.

## Link fields

A field that links to another record searches the records of the target shape, by
`rdfs:label`, by IRI, and by the predicates in `SEARCH_LABEL_PREDICATES` (by default
`skos:altLabel`). A record found by another name is listed under its label.

The search never offers the record being edited, in any link field of any shape, so no
record links to itself. Longer loops (a place within a place within the first one) are
not checked yet; see `TODO.md`, "Links that loop back to the same record". The nested
editors of helper shapes do not apply this rule yet.

## What the editor does with input before saving

The values are cleaned before they are sent, so the store does not collect stray
whitespace or locale-specific number formats:

- **Text.** Non-breaking spaces become plain spaces, and the ends are trimmed. A
  single-line field also has every run of whitespace collapsed to one space. A
  multi-line field keeps its line breaks and loses only spaces at the ends of lines.
  This applies to language-tagged text too.
- **Numbers.** A number field is plain text with a numeric keyboard on phones: no step
  arrows, and scrolling over it does not change the value. A decimal field
  (`xsd:decimal`) accepts a comma as the decimal point and stores a dot, since a phone in
  an Italian locale offers a comma: `45,4384` is stored as `45.4384`. An integer field
  (`xsd:integer`, `xsd:int` and the other integer types) accepts digits only, with an
  optional sign.
- **Dates.** A year-only or year-month value is stored as entered, never promoted to a
  full date.
- **IRIs and identifiers.** Trimmed.

## External identifiers

A schema can store an authority's identifier as plain text, the way Wikidata does, rather
than as a link: a VIAF ID `44588699`, a RISM ID `sources/990052516`. When the
`EXTERNAL_ID_LINKS` setting has a URL template for the field's predicate, and the value
passes the field's `sh:pattern`, the form shows the value with a link to the authority's
page. So do the graph explorer and the reader's HTML pages. How to set the templates is in
[custom-schema.md](custom-schema.md#external-identifiers).

### Pasting a link instead of the identifier

A curator usually has the authority's page open, so the editor accepts its link and keeps
only the identifier. It needs two things for a field, and uses nothing else:

- the field's predicate has a template in `EXTERNAL_ID_LINKS`, of which only the host is
  used;
- the field's property shape has an `sh:pattern`, anchored with `^…$`.

When the pasted text is an `http` or `https` link on the template's host (a leading
`www.` is ignored), the editor tries the end of the link's path, one segment at a time and
shortest first, and keeps the first part the pattern accepts. The query and the fragment
are ignored. It happens at once on paste, and when the cursor leaves the field, for a link
typed by hand. Anything else is left as typed, and the pattern check refuses it on save.

With the rfdb schema and the default setting:

| Field | Pasted | Stored |
| - | - | - |
| VIAF ID | `http://viaf.org/viaf/44588699` | `44588699` |
| VIAF ID | `https://www.viaf.org/en/viaf/44588699/?lang=it` | `44588699` |
| VIAF ID | `44588699` | `44588699` |
| RISM ID of a Manifestation | `https://rism.online/sources/990052516` | `sources/990052516` |
| RISM ID of a Person | `https://rism.online/sources/990052516` | kept, refused on save: a person's pattern is `^people/[0-9]+$` |
| VIAF ID | `https://viaf.org/viaf/44588699/viaf.xml` | kept, refused on save: no end of the path matches |
| VIAF ID | `https://www.wikidata.org/wiki/Q321084` | kept, refused on save: another host |

Limits:

- Only the end of the path is tried. A template with `$1` in the middle
  (`https://example.org/id/$1/page`) gets no reduction, so the curator types the
  identifier.
- The pattern must be anchored. An unanchored one such as `[0-9]+` matches inside any
  segment: from `https://example.org/x/44588699/abc7` it would keep `abc7`.
- A field without a template or without `sh:pattern` is never reduced.

## Validation

A record is checked twice:

1. **In the form, before sending.** Required fields (`sh:minCount` 1 or more),
   `sh:pattern` on text fields, and the number formats above. When a check fails, nothing
   is sent, and the form lists the fields to check.
2. **On the server, on save.** The curator validates the whole record with pySHACL
   against `VALIDATION_SCHEMA_PATH`, together with the records it links to
   ([architecture.md](architecture.md#validation-merge-behavior)). A record that does not
   conform is not saved, and the editor shows the violations.
