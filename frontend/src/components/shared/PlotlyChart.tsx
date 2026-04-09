import { lazy, Suspense } from 'react'
import type { PlotlyJSON } from '../../types'

// Lazy load plotly to avoid crashes on initial page load
const Plot = lazy(() => import('react-plotly.js'))

interface PlotlyChartProps {
  data?: unknown[]
  layout?: Record<string, unknown>
  title?: string
  plotlyJson?: PlotlyJSON
  className?: string
}

export function PlotlyChart({
  data,
  layout,
  title,
  plotlyJson,
  className = '',
}: PlotlyChartProps) {
  const chartData = data ?? plotlyJson?.data ?? []
  const chartLayout = layout ?? plotlyJson?.layout ?? {}

  const mergedLayout: Record<string, unknown> = {
    ...chartLayout,
    autosize: true,
    title: title || chartLayout.title,
    paper_bgcolor: '#FFFFFF',
    plot_bgcolor: '#FFFFFF',
    font: { color: '#3C3C3C', family: 'Trebuchet MS, sans-serif', ...((chartLayout.font as Record<string, unknown>) || {}) },
    colorway: ['#BE2BBB', '#5E6167', '#BBBCBC', '#7B2D8E', '#4A90A4', '#8BC34A', '#FF9800', '#E91E63', '#00BCD4', '#9C27B0'],
    xaxis: {
      gridcolor: '#F0EFED',
      linecolor: '#BBBCBC',
      ...((chartLayout.xaxis as Record<string, unknown>) || {}),
    },
    yaxis: {
      gridcolor: '#F0EFED',
      linecolor: '#BBBCBC',
      ...((chartLayout.yaxis as Record<string, unknown>) || {}),
    },
    margin: {
      l: 50,
      r: 30,
      t: title ? 50 : 30,
      b: 50,
      ...((chartLayout.margin as Record<string, unknown>) || {}),
    },
  }

  return (
    <div
      className={`rounded-lg border border-bms-gray-light overflow-hidden bg-white ${className}`}
    >
      {title && (
        <div className="px-4 py-2.5 border-b border-bms-gray-light bg-bms-gray-lightest">
          <h4 className="text-sm font-medium text-bms-gray-darkest font-bms">{title}</h4>
        </div>
      )}
      <Suspense
        fallback={
          <div className="h-64 p-4 space-y-3">
            <div className="h-4 w-1/3 rounded bg-bms-gray-light animate-pulse" />
            <div className="h-48 w-full rounded-lg bg-bms-gray-light animate-pulse" />
          </div>
        }
      >
        <Plot
          data={chartData as any[]}
          layout={mergedLayout as any}
          config={{
            responsive: true,
            displayModeBar: true,
            displaylogo: false,
          }}
          useResizeHandler
          className="w-full"
          style={{ width: '100%', minHeight: '300px' }}
        />
      </Suspense>
    </div>
  )
}

export default PlotlyChart
