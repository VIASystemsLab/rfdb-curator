# TODO — RossijskijFeatrDB

Open work grouped by area — **UI**, **Backend**, **DevOps** — with priority and
`REQUIRES BRAINSTORM` tags kept inline. Completed work is dropped once nothing open depends
on it; where an open task builds on something already shipped, that context is noted inline.
[Non-Goals](#non-goals) closes the file.

---

## UI

- [ ] **NEW FEATURE — REQUIRES BRAINSTORM — exploration view of connected sub-editions.**
  Given a starting entity (MusicalWork, Expression, …), show everything derived from it down the
  chain — its Expressions, their Manifestations, the Sources/Items — as one navigable view rather
  than node-by-node expansion in the graph explorer.
  **Approach — SPARQL-driven templates.** Each view is a template that pairs a layout with one or
  more SPARQL queries; the template is instantiated with the starting entity's IRI, the queries
  run against the read path (`dataexplorer-backend`), and the layout is hydrated with the result
  bindings. New views are then added by writing a query + template, not new frontend code.
  Open questions:
  - which entity types can be the starting point, and one template per type or a shared one;
  - which relations count as "sub-edition" (e.g. `lrmoo:R4_embodies`, `R76_is_derivative_of`, and
    since schema 3.0.0 `lrmoo:R2_is_derivative_of` and `lrmoo:R68_is_inspired_by` between Works) —
    encoded in the queries, so changeable without code;
  - template format and where templates live (files in the repo vs. RDF in the schema graph);
  - safety: only parameterised, read-only queries (SELECT/CONSTRUCT) with the IRI bound, never
    user-supplied SPARQL; result-size limits for large subtrees;
  - layout: tree vs. timeline; whether it lives in the graph explorer or in the curator.
- [ ] Auto-refresh entity lists (e.g. "has place" relations) when backend data changes behind the scenes.
- [ ] Records pagination with a default page size of 20 (frontend side; pairs with cursor-based SPARQL pagination under [Backend](#backend)).
- [ ] Real-time validation — debounced SHACL checking on blur/change via `POST /api/v1/curator/validate`. The route exists; the editor does not call it yet.
- [ ] UI language switch (English / Italian). The schema names shapes and fields in both languages (`sh:name`), and vocabulary concepts carry an Italian `rdfs:label` with an English `skos:altLabel`, but the backend picks English for every label (`_english_first` in [schema_extractor.py](rfdb-core/rfdb_core/schema_extractor.py), `preferred_label` in [graph.py](dataexplorer-backend/api/graph.py)). Let the user pick the language in each UI, defaulting to the browser's: the shapes and entity endpoints return every language (or take a `lang` parameter), and the frontends choose. Cover shape and field names, controlled-vocabulary labels, entity labels, and the options of a type choice (a shape-level `sh:xone`/`sh:or` of classes), whose branches carry labels in both languages and today show the English one.
- [ ] **DECIDE — the graph explorer's graph library.** It uses `reactflow` 11, the legacy
  line; its successor is `@xyflow/react` 12 (renamed package, API changes). Evaluate moving
  to it or to another library, against the explorer's needs (ELK layout, expanding nodes,
  bridge badges) and the wish to keep dependencies few. `reactflow` 11 accepts React 19.
- [ ] Warn on duplicate `owl:sameAs`: when a same-as value is entered, check whether another record already has it and warn the user (needs a backend lookup).
- [ ] Data Context Panel enhancements on top of the shipped read-only baseline (the panel plus its metadata API — `GET /api/v1/dataexplorer/meta/prefixes`, `GET /api/v1/dataexplorer/meta/graphs` with per-graph active/empty status, `GET /api/v1/dataexplorer/meta/files`):
  - [ ] Prefixes: per-entry `source` attribution (`schema` / `jsonld-context` / `runtime`); explicit prefix-drift warnings when mappings differ across schema, JSON-LD context, and runtime; copy Turtle prefix declaration / copy namespace IRI; search by prefix or namespace substring.
  - [ ] Phase 2 — operational guardrails: store health indicators, metadata freshness timestamp, schema/context mismatch diagnostics, actionable hints.
  - [ ] Phase 3 (optional, gated) — advanced operations: graph snapshot export, non-destructive graph diagnostics, controlled operational utilities. Keep the panel read-only in the baseline deployment; do not add delete/clear actions unless separately designed and approved.
- [ ] **Analyze and solve the Vite chunk-size warning.** `npm run build` warns that a chunk is
  larger than 500 kB after minification in both frontends: `curator-frontend` ships one
  1,336 kB JS chunk (383 kB gzip), `graphexplorer-frontend` one 2,112 kB chunk (651 kB gzip).
  Find what fills each chunk, then split it (dynamic `import()` for heavy views,
  `build.rollupOptions.output.manualChunks` for large dependencies) rather than raising
  `build.chunkSizeWarningLimit`.

- [ ] **Normalize whitespace in text inputs before saving.** The editor trims plain and
  typed values, but not language-tagged ones (`toTypedLiteral` in
  `curator-frontend/src/utils/jsonld.js`), so labels were saved with leading or trailing
  spaces (" La *forza dell'amore e dell'odio"@it, "Pallavicino, Stefano Benedetto "@it).
  Trim every literal, collapse runs of whitespace, and turn non-breaking spaces into plain
  ones. Decide whether the curator backend should normalize too, for API clients that skip
  the editor.

---

## Backend

### High priority

- [ ] **REQUIRES BRAINSTORM + USER APPROVAL — optimize startup bulk load of large vocab files.**
  The ~38 MB `data/glottolog_language.ttl` is re-loaded via `POST /store` on every startup
  ([curator-backend/core/seeder.py](curator-backend/core/seeder.py), [rfdb-core/rfdb_core/triplestore/oxigraph.py](rfdb-core/rfdb_core/triplestore/oxigraph.py) `load_turtle`).
  This is slow, and it needs the configurable `OXIGRAPH_LOAD_TIMEOUT` (default 300s) to finish
  at all. Options to brainstorm: skip re-seeding when the graph already holds the vocab
  (idempotency check), one-time offline load into a persisted Oxigraph volume, Oxigraph
  bulk-loader / native import instead of HTTP, streaming/chunked upload, or splitting vocab from
  large reference data. Decide and get user sign-off before implementing. (The Glottolog
  vocabulary itself is wired to `rfdbs:SourceShape` `dcterms:language`;
  this task concerns only how it is loaded, not the feature.) Dev stacks seed
  `data/glottolog_language_dev_subset.ttl` instead, which hides the cost there; production
  still loads the full file.

- [ ] **REQUIRES BRAINSTORM + USER APPROVAL — separate the reference data from the records.**
  Today one Oxigraph store, on one volume, holds both the data that rarely changes (the
  schema, the controlled vocabulary, Glottolog, and any external ontology loaded later such as
  LRMoo: none is loaded today, and SHACL validation runs RDFS inference without them) and the records curators edit. So wiping the records means wiping everything and
  reloading it all: after a live-suite run, a reset (`RESET_DATA_ON_STARTUP` erases every
  graph) or a fresh install, the reseed takes over 90 s. Goal: the reference data is loaded
  once and kept, the records can be wiped on their own, and a schema change replaces only
  the schema's data, never LRMoo or Glottolog. Options to study: two Oxigraph services, each
  with its own volume (the reader would query both, and SHACL validation needs both: check
  whether that means a federated `SERVICE` query or loading the reference data in memory);
  or one store with each source in its own named graph, wiped one graph at a time. Decide
  the layout, then revisit the startup-load item above, the seeder, the wipe procedure in
  `.agent-defs/testing.md` and `meta/graphs`.

- [ ] **REQUIRES BRAINSTORM — manage Julian vs Gregorian calendar dates.** Historical sources
  (especially pre-1918 Russian material) record dates in the Julian calendar, but XSD date
  datatypes carry no calendar-system information, so a value like `prism:publicationDate "1736"`
  is ambiguous about which calendar it is in. Decide how to record the calendar system and how
  to relate the as-in-source (Julian) value to a normalized (Gregorian) one — e.g. a
  calendar-system qualifier property, dual Julian/Gregorian properties, or a reified date node —
  plus backend conversion between the two. Spans schema (SHACL date fields), backend
  (validation/conversion; ties into the deferred cross-entity date-order check under
  [Platform & future](#platform--future)), and UI (date input picks a calendar; display can show
  both). Brainstorm the modeling and get user sign-off before implementing.

### Modeling & schema

Changes that touch only the SHACL shapes or the RDF model are tracked in the
schema repository, where this repository's `schema/rfdb_schema.ttl` comes from. Items here need work
in this repository too.

- [ ] **Migrate the deployed data to the 3.1.0 model.** The deployed store drifted from the model
  long before 3.x, so start by exporting it and validating it against
  `schema/rfdb_schema_no_recursion.ttl` to size the job.
  Known gaps: places need exactly one level (`core:City`, `core:PhysicalSite` for venues, …);
  subjects typed `cidoc:E89_Propositional_Object` become `source:Subject`, `skos:Concept` in
  `rfdb:SubjectScheme`; donors need `foaf:Agent` plus exactly one of Person/Organization; works
  linked from an Expression or Performance need both `lrmoo:F1_Work` and `mm:MusicEntity`; every
  `lrmoo:F1_Work` needs exactly one title; Agent Roles carry only declared properties; every
  subject, role and source type the curator created needs `skos:Concept` and its scheme
  (`rfdb:SubjectScheme`, `rfdb:RoleTypeScheme`, `rfdb:DocumentTypeScheme`). Back up
  first and count each change with a `SELECT` before writing.

- [ ] **Validate text and link form, not only structure.** The deployed data passed 3.1.0
  with errors the shapes do not catch:
  - labels with leading or trailing spaces
  - `owl:sameAs` pointing at a Wikidata web page (`https://www.wikidata.org/wiki/Q…`)
    instead of the entity IRI (`http://www.wikidata.org/entity/Q…`)
  - a Wikidata page IRI stored as the VIAF identifier (`wdt:P214`), which the `sh:pattern`
    on that field did catch

  Find out what SHACL can state for these (`sh:pattern` on literals, `sh:pattern` or
  `sh:nodeKind` on IRIs) and ask upstream for it, since the shapes are copied. Whatever
  SHACL cannot express belongs in the editor: normalize a Wikidata page URL to the entity
  IRI on input.

- [ ] **Links that loop back to the same record.** The link picker offers the record being
  edited, so a Place can fall within itself. The same holds for any shape whose link fields
  point at its own shape (`cidoc:P89_falls_within`, `skos:broader`, …). Fix it for every link
  field, not for Place:
  1. The picker leaves out the record being edited.
  2. For longer loops (A within B within A), find a general rule: a SHACL-SPARQL constraint
     upstream on every such property, or an editor check that walks the chain before saving.

- [ ] **Clearer help text for external identifiers.** The VIAF and RISM descriptions in the
  schema explain how Wikidata stores the value, not what a curator should type. They should
  say: paste the number (`44588699`) or the whole link. The editor rejects a pasted link
  (`http://viaf.org/viaf/44588699` fails the field's `sh:pattern`). It should keep the
  identifier from any link on the template's site: the shortest trailing part of the path
  that matches the pattern. That works for VIAF and RISM alike. The descriptions are copied
  from upstream, so ask there once the editor accepts links.

- [ ] **Links that state several classes, in the class-only fallback.** A link field picks its
  candidates from the form its `sh:node` names, which is the intended path; every link in the
  rfdb schema names one. Only a link without `sh:node` falls back to its `sh:class`, and the
  field descriptor's `nodeClass` holds one class: with `sh:class lrmoo:F1_Work, mm:MusicEntity`
  it carries whichever rdflib returns first (`graph.value` in `_extract_property`,
  [schema_extractor.py](rfdb-core/rfdb_core/schema_extractor.py)). Such a fallback picker would
  also offer records that have only one of the classes, and saving one fails validation. Fix
  when a schema needs it: add every class to the descriptor (e.g. `nodeClasses`) and have the
  fallback search match all of them. Validation is not affected; it reads the schema.
- [ ] Complete the shape-role policy for nested shapes and helper records (see [architecture.md](docs/architecture.md#shape-role-policy)).
- [ ] Check bridge-node removal and the rollback of a failed write against Oxigraph. `tests/curator/test_agent_role_nested.py` covers them on an rdflib-backed store double; the live suite covers adding, editing in place and deleting, not these two.
- [ ] Improve JSON-LD handling for nested forms and repeated multilingual values.
- [ ] Expand the controlled-vocabulary seed set.

### Data, search & export

- [ ] Replace OFFSET-based pagination with cursor-based SPARQL pagination for large graphs.
- [ ] **Investigate graph/explorer read-path performance (measure before optimizing).** Several
  unmeasured costs worth profiling: (a) `relation_predicates()` re-derives the relation-predicate
  set from all shapes on every `GET /api/v1/dataexplorer/graph/node` call — memoizing it on `app.state` was
  considered but is of **dubious** benefit until measured, and would need to invalidate on schema
  reload; (b) the explorer eagerly prefetches one `GET /api/v1/dataexplorer/graph/node` per collapsed node, so
  expanding a high-degree hub fans out into many concurrent requests (browser-throttled, deduped,
  but chatty) — consider a concurrency cap or hover-gated prefetch; (c) that endpoint returns a
  node's full edge list even when the client only needs a link *count*, so a cheap degree/COUNT
  (a general node-stats capability, not a bespoke route) may beat reusing `getNode` for counts.
  Profile first, then decide which — if any — are worth it. Pairs with cursor-based pagination above.
- [ ] **DECIDE — reads when the store is down.** The reader's list, count and search routes
  answer with empty results when Oxigraph is unreachable (now with a logged warning), while
  fetching one entity, the graph and the meta routes answer 503. Empty keeps the sidebar
  usable, but the editor then shows "no records", which reads as data loss. Options: 503
  everywhere and a "store unreachable" state in both UIs, or keep empty answers and add a
  store-health indicator (see the Data Context Panel's Phase 2 under [UI](#ui)).
- [ ] Smarter search ranking that favours edit distance without relying on a server-side cap or limit.
- [ ] Bulk import (Excel/CSV → RDF).
- [ ] Data export (RDF, JSON-LD, CSV) — the triples-only export, distinct from the full snapshot below.
  **Already served at *resource* granularity:** `GET /rdf/data/{id}` returns any single
  resource as Turtle, JSON-LD, RDF/XML or N-Triples (`?_mediatype=`, or an `Accept` header).
  What remains here is *dataset* granularity — a whole graph or a shape's worth of entities in
  one file — plus CSV, which the conneg layer deliberately does not do because a tabular
  projection of a graph needs a chosen shape, not a serializer.
- [ ] **REQUIRES BRAINSTORM — full snapshot export (schema + data + files).** A consistent,
  restorable export of the whole curated state — SHACL schema graph, the data graph(s), and the
  Garage-stored digital-copy blobs — not just a triples dump. Leaning toward a background export
  script (`curator-backend/scripts/`) producing versioned/timestamped snapshots rather than a UI feature.
  Open questions: bundle format (tar of `schema.ttl` + `data.ttl`/`data.nq` + `files/` + a manifest
  linking digital-copy IRIs → blob keys); point-in-time consistency across Oxigraph + Garage
  (snapshot ordering / brief read lock vs. reconcile-after); trigger (cron via the existing
  scheduler? on-demand CLI? both?); where snapshots land (local volume vs. a dedicated Garage
  bucket); whether it doubles as the backup/restore path; and a matching import/restore counterpart.
- [ ] Audit trail / change history.
- [ ] Pre-flight check: validate the SHACL shapes for consistency before the server starts, rejecting unsupported features/paradigms (e.g. shapes without a `targetClass`). Already rejected at load: conflicting `sh:declare` prefixes, more than one `owl:versionInfo`, and a cycle of shape-level `sh:node`.

### Platform & future

- [ ] **FUTURE (next release) — base IRIs with any path.** `DATA_BASE_URI` and
  `SCHEMA_BASE_URI` are settings, but the IRIs only resolve when their paths are
  `/rdf/data/` and `/rdf/schema/`: the proxy forwards only `/rdf/*`
  (`proxy/Caddyfile`), and the reader's routes are fixed in
  `dataexplorer-backend/api/resource.py`. With another path, records still save
  and edit, but visiting an IRI, the links on the reader's HTML pages and opening
  uploaded PDFs from the editor all 404. To plan: register the reader's routes at
  each base's path, have the proxy route those paths from the environment, and
  check the frontends' `/rdf/` assumptions (`resolveFileUrl`, `fileDownloadUrl`
  and `entityPageUrl` in `curator-frontend/src/api/client.js`, the graph
  explorer's client). Until then [docs/custom-schema.md](docs/custom-schema.md)
  tells a fork to keep the paths.
- [ ] **DEFERRED — cross-entity date-order check.** E.g. an Expression's creation date should
  be after its Work's, and a Manifestation's after its Expression's. Too specific and strict to
  enforce now: historical dates are often approximate or uncertain. Reconsider once the
  Julian/Gregorian modelling is settled.
- [ ] **FUTURE — multi-user editing.** The editor assumes a single concurrent curator. No optimistic
  locking or transactions: concurrent edits to the same entity can interleave (delete-then-insert
  update flow in `curator-backend/api/data.py`), and cross-store operations (Oxigraph triples +
  Garage objects) are not atomic. Needed before multiple curators work simultaneously: conflict
  detection (e.g. ETag/version triple per entity) and a saga/compensation pattern for
  file-upload + triple-write. File ids are random 12-hex suffixes; nothing checks them against
  existing ones.
- [ ] **FUTURE — storage.** Evaluate LanceDB for digital-copy storage once basic PDF upload (Garage)
  ships in production. Idea: store PDF text + page embeddings alongside blobs to make scanned
  sources semantically searchable, not just downloadable. Kept low-risk by the
  `rfdb-core/rfdb_core/file_storage.py` seam — a later, isolated swap. Trade-offs: embedded (no
  separate S3 service) and unlocks semantic search, but is not blob-first, has no S3 API, and
  needs an OCR/embedding pipeline.
- [ ] **Triplestore seam: open points for a second store.** The `TripleStore` seam is in
  [rfdb-core/rfdb_core/triplestore/](rfdb-core/rfdb_core/triplestore/): a runtime-checkable
  Protocol (`base.py`), `OxigraphStore` as the only implementation, and a
  `build_triplestore(settings)` factory keyed on the `TRIPLESTORE` env var, so a second store is a
  config change, not an edit to a handler. Both services reach the store only through
  `app.state.store`, and [tests/core/test_triplestore_contract.py](tests/core/test_triplestore_contract.py)
  is the conformance suite. Deferred until a second implementation is actually attempted:
  - [ ] **Seam method naming.** The Protocol uses the Oxigraph client's names (`query`, `construct`, `update`,
    `load_turtle`, `clear_store`, `health`, `from_clause`, `with_clause`, `graph`) because renaming
    would touch ~20 call sites and ~12 test doubles for zero behavioural gain. Revisit when a store
    with a different scoping model is added — that is the moment names get tested against reality
    rather than taste. Candidates: `query` → `query_select` (it only does SELECT), `construct` →
    `query_construct`, and replacing the raw `from_clause()`/`with_clause()` SPARQL fragments with a
    scoping object.
  - [ ] **Bulk-load path** — ties into the startup bulk-load item above; `load_turtle` currently
    assumes the Graph Store Protocol.
  - [ ] **Transaction/atomicity semantics** differ across stores and are not modelled by the seam.
  - [ ] **How much to lean on plain SPARQL 1.1 vs. per-store adapters** — unanswerable until there
    are two adapters.

---

## DevOps

- [ ] **Single entry point over plain HTTP, for hosts without a domain.** The test VM (VPN
  only, reached by IP) runs the dev compose file with every service on its own port. The
  production compose file already puts everything behind Caddy on one port, with paths, but
  it assumes HTTPS: the Caddy site address, the CORS origins and `VITE_EXPLORER_BASE` are
  all built as `https://${RFDB_DOMAIN}`. Make the scheme a setting (for example
  `RFDB_SCHEME`, default `https`) that all three read. With `http` and an IP as
  `RFDB_DOMAIN`, Caddy serves plain HTTP and requests no certificate. Then move the VM to
  the production compose file.

> Context — the digital-copy upload-first subsystem (staging → `registered/` promotion,
> `rfdb-core/rfdb_core/file_storage.py`, `curator-backend/scripts/cleanup_files.py`, `GET /api/v1/dataexplorer/meta/files`)
> is shipped and live-verified in dev. The upload lands on
> `curator-backend` and the **published** download on `dataexplorer-backend` — a copy becomes
> published when a parent entity references it in RDF, never by which storage prefix holds its
> bytes. Until then it is curator working state, previewable only via
> `GET :8000/api/v1/curator/files/staged/{fileId}`. A file referenced in RDF but still under `staged/` means a
> promotion did not complete: it still downloads, but with `X-RFDB-File-State: awaiting-promotion`
> and a warning — treat that header as a signal the cleanup run below is overdue. The first two
> items below cover production deployment and operation.

- [ ] **NEXT — Garage v2.4.1 → v2.6.0 (Dependabot PR #23).** Release notes read
  ([v2.5.0](https://github.com/deuxfleurs-org/garage/releases/tag/v2.5.0),
  [v2.6.0](https://github.com/deuxfleurs-org/garage/releases/tag/v2.6.0)); nothing in them
  touches how RFDB uses Garage:
  - Bucket lifecycle endpoints now need an owner key (breaking in v2.5.0): unused here.
  - Quota check added to CopyObject, which the promotion to `registered/` uses: no quota is set.
  - Optional new `garage.toml` endpoint key and an admin web interface: neither needed for one
    node with no `[admin]` section.
  - **No downgrade:** a node that has run v2.5.0 or later must not go back to v2.4.1. Only dev
    volumes are affected while production Garage is not deployed; once it is, back up its
    volumes before any Garage upgrade.

  Left before merging: on the dev stack with the new image, upload a scan, promote it by
  saving a record that references it, and download it from the data explorer.
- [ ] **OPERATIONAL — run the file-storage cleanup periodically:** `docker compose exec curator-backend python scripts/cleanup_files.py` (add `--dry-run` to preview). Purges abandoned staged uploads (>24h), unreferenced registered files (>24h grace), and orphaned digital-copy nodes. The Data Context Panel "File storage" section shows when counts grow.
- [x] **DONE — production digital-copy storage.** `garage` is in [docker-compose.prod.yml](docker-compose.prod.yml) on the `internal` network only (never on `edge`), with `read_only`, `no-new-privileges` and tmpfs hardening; [proxy/Caddyfile](proxy/Caddyfile) sets `request_body max_size {$RFDB_MAX_UPLOAD}` on the curator prefix, which is the only prefix that accepts uploads; the S3 wiring reaches both backends from one YAML anchor. Documented in [deployment.md](docs/deployment.md#production-deployment) (topology table + runbook). **Not yet deployed anywhere** — see the status note at that heading.
- [ ] **FUTURE — scale the production deployment.** The curator runs one uvicorn worker
  (`docker-compose.prod.yml`), enough for a few curators: every worker runs the startup seed,
  so two workers load the vocabulary twice at once into an Oxigraph capped at one CPU. Before
  adding workers: seed once with `scripts/seed.py` and set `SEED_VOCAB_ON_STARTUP=false` for
  the web process, then raise `--workers` and the CPU and memory limits of the curator and of
  Oxigraph together. The reader seeds nothing, so its workers can grow on their own. Past one
  host, the single Oxigraph and Garage instances are the limit; multi-user editing (above)
  also has to land before several curators write at once.
- [ ] **DECIDE — the script that makes `data/glottolog_language_dev_subset.ttl`.** The file is
  committed, but the script that cut it from `data/glottolog_language.ttl` is not, so nobody
  can rebuild it or change the language list. Decide whether to commit it (and where:
  `scripts/`, or beside the data), and whether it should run as part of updating Glottolog.
- [ ] **Live HTTP suite on another schema.** `tests/curator/test_backend_api_data.py`
  follows the rfdb shapes, so against another schema it skips (it reads the namespaces from
  `meta/schema`, so another `DATA_BASE_URI` is fine). Covering any schema would mean
  building the payloads from the form schemas.
- [ ] **Test structure cleanup.** Store doubles have drifted: test files each write their own
  capturing or rdflib-backed store; share one of each. The live-store probes in
  `tests/core/test_triplestore_contract.py` and `tests/curator/test_validation_merge_planner.py`
  only open a TCP connection, once: share one helper that checks `/health`, as the live
  suite's fixture now does. App-import helpers are repeated in four files; a per-suite
  fixture would do.
- [ ] **Review the documentation: content, coherence, structure and style.** `README.md` and
  `docs/` (seven files). Check every statement against the code, remove what is said twice
  (one home, links elsewhere), make the files agree with each other and with
  `.agent-defs/`, and give each a clear scope. Apply `.agent-defs/language.md` throughout:
  it holds for every published text, and the docs still carry over a hundred em dashes.
- [ ] **DECIDE — how code and tests get their settings.** Each service builds one settings
  object when `core/config.py` is imported, and 13 modules import it directly. Tests override
  it by patching that object or by dropping `core.config` from `sys.modules` and re-importing,
  so results can depend on import order. Reconsider passing settings in (for example
  FastAPI's cached `get_settings()` with `Depends`, swapped in tests through
  `app.dependency_overrides`), refactor the tests to match, and record the practice in the
  rules (`python-package.md`, configuration).
- [ ] **DECIDE — a code formatter for the frontends.** The Python side is formatted by
  `ruff format`; the two frontends have only ESLint, so layout is kept by hand. Weigh adding
  Prettier (run in the containers, checked in CI and pre-commit): one consistent style and no
  layout review, against a new dev dependency, a first run that reformats many files in one
  commit, and overlap with ESLint's style rules (`eslint-config-prettier` would be needed).
- [ ] Investigate what dominates build/deploy time (backend especially) and whether it can be sped up.
- [ ] Set up automated release to GitHub Releases and the GitHub package registry.
- [ ] Verify versioning and commit tagging work with GitHub Actions (automatic release from tagged commits).

---

## Non-Goals

The initial version does not aim to:

- implement a full ontology editor;
- replace SHACL authoring tools;
- provide complex graph visualization;
- automate ontology migration;
- infer inverse relations unless required by the schema;
- enforce constraints not present in SHACL;
- replace expert data curation.
