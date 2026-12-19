/**
 * Scrollable list of stored entities for the active SHACL shape.
 *
 * Fetches from GET /api/v1/dataexplorer/entities whenever shape, query, or refreshKey changes.
 * refreshKey is incremented by the parent after a successful save so the list
 * updates without a full page reload.
 *
 * Records with multiple rdfs:label values are deduplicated server-side;
 * each row shows one compact IRI, the primary label, and an optional lang chip.
 *
 * Props:
 *   shape       {object}       - Active SHACL shape descriptor from /api/v1/dataexplorer/shapes
 *   selected    {object|null}  - Currently selected record (used for highlight)
 *   refreshKey  {number}       - Increment to trigger a data re-fetch
 *   onEdit      {function}     - Called with a record to load it into the form
 *   onView      {function}     - Called with a record to show it in the inspector only
 *   onDelete    {function}     - Called with no arguments after a successful delete,
 *                                so the parent can refresh the sidebar counts
 */
import { useEffect, useState } from 'react'
import { apiClient } from '../api/client.js'
import { compactIri } from '../utils/prefixes.js'
import Icon from './Icon.jsx'
import './ShapeRecordList.css'

/** Pause after the last keystroke before searching. */
const SEARCH_DEBOUNCE_MS = 250

export default function ShapeRecordList({
  shape,
  selected,
  refreshKey = 0,
  onEdit,
  onView,
  onDelete,
}) {
  const [records, setRecords] = useState([])
  const [total, setTotal] = useState(0)
  const [query, setQuery] = useState('')
  const [loading, setLoading] = useState(false)
  const [deletingId, setDeletingId] = useState(null)

  const [error, setError] = useState(null)

  useEffect(() => {
    if (!shape) return
    // Ignore a response for an older shape, query or refresh, so a slow
    // earlier search cannot land last; debounce typing so each keystroke
    // does not fire a request.
    let ignore = false
    setLoading(true)
    const timer = setTimeout(
      () => {
        apiClient
          .listData(shape.id, { q: query })
          .then((res) => {
            if (ignore) return
            setRecords(res.items ?? [])
            setTotal(res.total ?? 0)
            setError(null)
          })
          .catch((err) => {
            if (ignore) return
            // Clear the list too, so another shape's or query's records are not
            // shown as if they were this one's.
            setRecords([])
            setTotal(0)
            setError(err?.response?.data?.detail || err.message || 'Could not load records')
          })
          .finally(() => {
            if (!ignore) setLoading(false)
          })
      },
      query ? SEARCH_DEBOUNCE_MS : 0
    )
    return () => {
      ignore = true
      clearTimeout(timer)
    }
  }, [shape, query, refreshKey])

  const handleDelete = async (rec) => {
    if (!window.confirm('Delete this record? This cannot be undone.')) return
    setDeletingId(rec.id)
    try {
      await apiClient.deleteEntity(rec.id, shape?.id)
      setRecords((prev) => prev.filter((r) => r.id !== rec.id))
      setTotal((t) => t - 1)
      onDelete?.() // notify parent to refresh counts
    } catch (err) {
      alert('Delete failed: ' + (err?.response?.data?.detail || err.message))
    } finally {
      setDeletingId(null)
    }
  }

  // Hide edit/delete for read-only reference vocab AND for helper-bridge shapes
  // (AgentRole, DigitalCopy) — those are managed only from their parent's form,
  // so the Records list is browse/view-only.
  const isReadOnly = shape?.readOnly === true || shape?.shapeRole === 'helper-bridge'

  return (
    <div className="record-list">
      <div className="record-list-header">
        <span className="record-list-count">{total} records</span>
        <input
          className="record-list-search"
          type="search"
          placeholder="Filter…"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
        />
      </div>

      {loading && <div className="record-list-loading">Loading…</div>}
      {error && (
        <div className="record-list-error" role="alert">
          {error}
        </div>
      )}

      <ul className="record-list-items">
        {records.map((rec) => (
          <li key={rec.id} className={`record-item ${selected?.id === rec.id ? 'active' : ''}`}>
            <div className="record-row-flex">
              <div className="record-main">
                <span className="record-id mono">{compactIri(rec.id)}</span>
                <span className="record-label-row">
                  <span className="record-label">{rec.label ?? '—'}</span>
                  {rec.labelLang ? <span className="record-lang-tag">{rec.labelLang}</span> : null}
                </span>
              </div>
              <span className="record-actions">
                {!isReadOnly && (
                  <button
                    className="record-action-btn"
                    title="Edit"
                    onClick={(e) => {
                      e.stopPropagation()
                      onEdit?.(rec)
                    }}
                  >
                    <Icon name="Pencil" aria-label="Edit" />
                  </button>
                )}
                <button
                  className="record-action-btn"
                  title="See details"
                  onClick={(e) => {
                    e.stopPropagation()
                    onView?.(rec)
                  }}
                >
                  <Icon name="Eye" aria-label="See details" />
                </button>
                {!isReadOnly && (
                  <button
                    className="record-action-btn"
                    title="Delete"
                    disabled={deletingId === rec.id}
                    onClick={(e) => {
                      e.stopPropagation()
                      handleDelete(rec)
                    }}
                  >
                    <Icon name="Trash" aria-label="Delete" />
                  </button>
                )}
              </span>
            </div>
          </li>
        ))}
        {!loading && !error && records.length === 0 && (
          <li className="record-empty">No records found</li>
        )}
      </ul>
    </div>
  )
}
