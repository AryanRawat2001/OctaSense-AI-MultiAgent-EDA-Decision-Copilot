import { useState, useMemo } from 'react'

interface DataTableProps {
  data?: Record<string, unknown>[]
  headers?: string[]
  rows?: (string | number | undefined)[][]
  maxRows?: number
  className?: string
}

function truncate(value: unknown, maxLen = 40): string {
  const str = value == null ? '' : String(value)
  return str.length > maxLen ? str.slice(0, maxLen) + '...' : str
}

export function DataTable({
  data,
  headers,
  rows,
  maxRows = 20,
  className = '',
}: DataTableProps) {
  const [sortCol, setSortCol] = useState<number | null>(null)
  const [sortAsc, setSortAsc] = useState(true)

  // Normalize: support both { data } and { headers, rows } APIs
  const normalizedColumns = useMemo(() => {
    if (headers) return headers
    if (data && data.length > 0) return Object.keys(data[0])
    return []
  }, [data, headers])

  const normalizedRows = useMemo(() => {
    if (rows) return rows
    if (data) return data.map((row) => normalizedColumns.map((col) => row[col] as string | number | undefined))
    return []
  }, [data, rows, normalizedColumns])

  const sortedRows = useMemo(() => {
    if (sortCol === null) return normalizedRows.slice(0, maxRows)
    const sorted = [...normalizedRows].sort((a, b) => {
      const av = a[sortCol]
      const bv = b[sortCol]
      if (av == null && bv == null) return 0
      if (av == null) return 1
      if (bv == null) return -1
      if (typeof av === 'number' && typeof bv === 'number') {
        return sortAsc ? av - bv : bv - av
      }
      const sa = String(av)
      const sb = String(bv)
      return sortAsc ? sa.localeCompare(sb) : sb.localeCompare(sa)
    })
    return sorted.slice(0, maxRows)
  }, [normalizedRows, sortCol, sortAsc, maxRows])

  const handleSort = (colIdx: number) => {
    if (sortCol === colIdx) {
      setSortAsc(!sortAsc)
    } else {
      setSortCol(colIdx)
      setSortAsc(true)
    }
  }

  if (normalizedColumns.length === 0) {
    return <p className="text-bms-gray italic text-sm font-bms">No data to display.</p>
  }

  return (
    <div className={`overflow-x-auto rounded-lg border border-bms-gray-light bg-white font-bms ${className}`}>
      <table className="min-w-full text-sm">
        <thead className="bg-bms-gray-light sticky top-0">
          <tr>
            {normalizedColumns.map((col, i) => (
              <th
                key={i}
                onClick={() => handleSort(i)}
                className="px-3 py-2 text-left font-medium text-bms-gray-dark cursor-pointer hover:bg-bms-purple/5 whitespace-nowrap select-none"
              >
                {col}
                {sortCol === i && (
                  <span className="ml-1">{sortAsc ? '\u25B2' : '\u25BC'}</span>
                )}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {sortedRows.map((row, i) => (
            <tr
              key={i}
              className={`${i % 2 === 0 ? 'bg-white' : 'bg-bms-gray-lightest'} hover:bg-bms-purple/5 transition-colors`}
            >
              {row.map((cell, ci) => (
                <td
                  key={ci}
                  className="px-3 py-1.5 text-bms-gray-dark whitespace-nowrap border-t border-bms-gray-light"
                  title={String(cell ?? '')}
                >
                  {truncate(cell)}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
      {normalizedRows.length > maxRows && (
        <div className="px-3 py-2 text-xs text-bms-gray bg-bms-gray-light border-t border-bms-gray-light">
          Showing {maxRows} of {normalizedRows.length} rows
        </div>
      )}
    </div>
  )
}

export default DataTable
