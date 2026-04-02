import { useState } from 'react'
import { ChevronUp, ChevronDown, ChevronsUpDown } from 'lucide-react'
import { SkeletonTable } from '../ui/Skeleton.jsx'
import { EmptyState } from '../ui/EmptyState.jsx'
import clsx from 'clsx'

/**
 * Generic sortable data table.
 * @param {Array} columns - [{ key, label, render, sortable, className }]
 * @param {Array} data
 * @param {boolean} loading
 */
export function DataTable({ columns, data, loading, emptyState }) {
  const [sortKey, setSortKey] = useState(null)
  const [sortDir, setSortDir] = useState('asc')

  const handleSort = (key) => {
    if (sortKey === key) {
      setSortDir(d => d === 'asc' ? 'desc' : 'asc')
    } else {
      setSortKey(key)
      setSortDir('asc')
    }
  }

  const sorted = [...(data || [])].sort((a, b) => {
    if (!sortKey) return 0
    const av = a[sortKey]; const bv = b[sortKey]
    if (av == null) return 1
    if (bv == null) return -1
    const cmp = av < bv ? -1 : av > bv ? 1 : 0
    return sortDir === 'asc' ? cmp : -cmp
  })

  if (loading) return <SkeletonTable rows={5} cols={columns.length} />

  return (
    <div className="overflow-x-auto">
      <table className="table-base">
        <thead>
          <tr>
            {columns.map(col => (
              <th key={col.key} className={col.className}>
                {col.sortable ? (
                  <button
                    onClick={() => handleSort(col.key)}
                    className="flex items-center gap-1 hover:text-white/70 transition-colors"
                  >
                    {col.label}
                    {sortKey === col.key
                      ? sortDir === 'asc'
                        ? <ChevronUp size={12} className="text-brand-500" />
                        : <ChevronDown size={12} className="text-brand-500" />
                      : <ChevronsUpDown size={12} className="opacity-40" />
                    }
                  </button>
                ) : col.label}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {sorted.length === 0 ? (
            <tr>
              <td colSpan={columns.length}>
                {emptyState || <EmptyState />}
              </td>
            </tr>
          ) : (
            sorted.map((row, i) => (
              <tr key={row.id || i} className="animate-fade-in">
                {columns.map(col => (
                  <td key={col.key} className={col.tdClass}>
                    {col.render ? col.render(row[col.key], row) : row[col.key]}
                  </td>
                ))}
              </tr>
            ))
          )}
        </tbody>
      </table>
    </div>
  )
}
