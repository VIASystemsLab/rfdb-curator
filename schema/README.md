# schema/

`rfdb_schema.ttl` is the SHACL schema this repository runs with: the RossijskijFeatr
(rfdb) model, used by the services, the tests and the demo.
`rfdb_schema_no_recursion.ttl` is the same schema without the link-level `sh:node`
that a link's `sh:class` already covers, derived upstream; the curator validates
saves against it (`VALIDATION_SCHEMA_PATH`). It is maintained
upstream and copied here from a tagged release, together with the vocabulary and
example data that go with it. Model changes go upstream, not into these files.

## Copied version

| | |
| - | - |
| Upstream | <https://github.com/VIASystemsLab/rfdb-schema> |
| Release | `v3.1.1` (`owl:versionInfo "3.1.1"` in `rfdb_schema.ttl`) |
| Commit | `18956e75fa33fd284efe48e7888f0174504a5ed7` |
| Copied | 2026-12-20 |

| Local file | Upstream path | Git blob id at the release |
| - | - | - |
| `schema/rfdb_schema.ttl` | `schema/schema.ttl` | `8baa2bca99b8b417d8f4f5064a6bce0c71d7c207` |
| `schema/rfdb_schema_no_recursion.ttl` | `schema/schema_no_recursion.ttl` | `3ac2b92added44c29a2f452ab9a20289dbf00572` |
| `data/rfdb_vocab.ttl` | `data/vocab.ttl` | `f690716c081a3e1dbaaac1112b56e13859b232e5` |
| `data/rfdb_data.ttl` | `data/examples/data.ttl` | `393fbe865c52247937f985e2ebf17200514b22e6` |

## Checking the copy

Each local file must hash to the blob id in the table, and `owl:versionInfo` in
`rfdb_schema.ttl` must match the release. From the repository root:

```sh
git hash-object schema/rfdb_schema.ttl schema/rfdb_schema_no_recursion.ttl data/rfdb_vocab.ttl data/rfdb_data.ttl
```

To confirm the ids against upstream, run this in a clone of the upstream
repository, with the release tag in place of `<tag>`:

```sh
git ls-tree <tag> schema/schema.ttl schema/schema_no_recursion.ttl data/vocab.ttl data/examples/data.ttl
```

## Updating to a newer release

1. Read the upstream `CHANGELOG.md` between the copied release and the new one.
   A MAJOR release changes what validates.
2. Copy the four files from the new tag. The local names differ from the
   upstream paths (each carries the `rfdb_` prefix, so a fork's own files can sit
   next to them), so copy each upstream path to its local name from the table.
   With a clone of the upstream repository at `<clone>` and the new tag in place
   of `<tag>`, from the repository root:

   ```sh
   git -C <clone> show <tag>:schema/schema.ttl > schema/rfdb_schema.ttl
   git -C <clone> show <tag>:schema/schema_no_recursion.ttl > schema/rfdb_schema_no_recursion.ttl
   git -C <clone> show <tag>:data/vocab.ttl > data/rfdb_vocab.ttl
   git -C <clone> show <tag>:data/examples/data.ttl > data/rfdb_data.ttl
   ```

   `git show` writes the files exactly as committed at the tag, so their blob
   ids match the ones `git ls-tree` reports there.
3. Update both tables above.
4. Run the three test suites (see [docs/development.md](../docs/development.md)).
5. Commit the files and this record together, as one change.

## Using another schema

Add your own schema file next to `rfdb_schema.ttl` and point `SCHEMA_PATH` at it
(see [docs/custom-schema.md](../docs/custom-schema.md)). The services read
the CURIE prefix map from the schema's `sh:declare` declarations, so declare
there every prefix the schema and the data files use.
