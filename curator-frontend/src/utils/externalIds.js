/**
 * Links for external identifiers stored as bare text (a VIAF ID "293925180",
 * a RISM ID "sources/990052516").
 *
 * The template comes from the field descriptor's `linkTemplate`, which the
 * backend fills from the EXTERNAL_ID_LINKS setting; `$1` marks where the
 * identifier goes. Each path segment is percent-encoded and `/` is kept, as the
 * backend's rfdb_core.external_ids does.
 */
export function externalIdUrl(template, identifier) {
  const encoded = String(identifier).trim().split('/').map(encodeURIComponent).join('/')
  return template.replace('$1', encoded)
}

/**
 * The identifier inside a pasted link, so a curator can paste the page they have open.
 *
 * When `input` is a URL on the template's site (scheme and a leading "www." ignored),
 * returns the shortest trailing part of its path that matches the field's `pattern`:
 * "http://viaf.org/viaf/44588699" gives "44588699", and
 * "https://rism.online/sources/990052516" gives "sources/990052516". The rule comes from
 * configuration only (the template from EXTERNAL_ID_LINKS, the pattern from the schema's
 * sh:pattern), so it needs no code per site. Anything else, a bare
 * identifier included, is returned unchanged for the field's own validation to judge.
 * The rule, with examples and its limits (only the end of the path is tried; the pattern
 * must be anchored), is documented in docs/editor.md, "Pasting a link instead of the
 * identifier".
 */
export function identifierFromUrl(template, pattern, input) {
  const text = String(input ?? '').trim()
  if (!template || !pattern || !/^https?:\/\//i.test(text)) return input
  const host = (url) => url.hostname.replace(/^www\./, '')
  try {
    const url = new URL(text)
    if (host(url) !== host(new URL(template.replace('$1', 'x')))) return input
    const re = new RegExp(pattern)
    const parts = url.pathname.split('/').filter(Boolean).map(decodeURIComponent)
    for (let i = parts.length - 1; i >= 0; i -= 1) {
      const candidate = parts.slice(i).join('/')
      if (re.test(candidate)) return candidate
    }
  } catch {
    // Not a parseable URL, or a malformed escape: leave it to validation.
  }
  return input
}
