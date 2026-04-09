import React from 'react'
import ReactMarkdown from 'react-markdown'
import { Lightbulb, TrendingUp, GitBranch, BarChart3, AlertCircle, Layers, Zap } from 'lucide-react'
import type { StepResults } from '../../types'

interface InsightsResultsProps {
  results: StepResults
}

const importanceConfig: Record<string, { border: string; badge: string; bg: string }> = {
  high: { border: 'border-l-red-500', badge: 'bg-red-50 text-red-700 border border-red-200', bg: 'bg-red-50/30' },
  medium: { border: 'border-l-amber-500', badge: 'bg-amber-50 text-amber-700 border border-amber-200', bg: 'bg-amber-50/30' },
  low: { border: 'border-l-emerald-500', badge: 'bg-emerald-50 text-emerald-700 border border-emerald-200', bg: 'bg-emerald-50/30' },
}

const categoryConfig: Record<string, { icon: React.ReactNode; color: string; bg: string }> = {
  trend: { icon: <TrendingUp className="w-4 h-4" />, color: '#8B5CF6', bg: '#8B5CF620' },
  correlation: { icon: <GitBranch className="w-4 h-4" />, color: '#00B5CE', bg: '#00B5CE20' },
  segment: { icon: <Layers className="w-4 h-4" />, color: '#BE2BBB', bg: '#BE2BBB20' },
  anomaly: { icon: <AlertCircle className="w-4 h-4" />, color: '#EF4444', bg: '#EF444420' },
  distribution: { icon: <BarChart3 className="w-4 h-4" />, color: '#F59E0B', bg: '#F59E0B20' },
  general: { icon: <Zap className="w-4 h-4" />, color: '#3BB89E', bg: '#3BB89E20' },
}

const InsightsResults: React.FC<InsightsResultsProps> = ({ results }) => {
  const insights = results.insights ?? []

  return (
    <div className="space-y-6 font-bms">
      {results.summary && (
        <div className="rounded-lg overflow-hidden border border-gray-200 shadow-sm">
          <div className="h-1" style={{ background: 'linear-gradient(90deg, #F59E0B, #BE2BBB, #00B5CE)' }} />
          <div className="p-6 bg-gradient-to-br from-amber-50/30 to-white">
            <div className="flex items-center gap-3 mb-4">
              <div className="flex items-center justify-center w-10 h-10 rounded-lg" style={{ background: 'linear-gradient(135deg, #F59E0B, #D97B5A)' }}>
                <Lightbulb className="w-5 h-5 text-white" />
              </div>
              <div>
                <h2 className="text-lg font-bold text-bms-gray-darkest">Key Insights</h2>
                <p className="text-xs text-bms-gray-dark">{insights.length} patterns discovered</p>
              </div>
            </div>
            <div className="prose prose-sm max-w-none text-bms-gray-dark leading-relaxed prose-headings:text-bms-gray-darkest prose-strong:text-bms-gray-darkest">
              <ReactMarkdown>{results.summary}</ReactMarkdown>
            </div>
          </div>
        </div>
      )}

      {insights.length > 0 && (
        <div className="space-y-4">
          {insights.map((insight, index) => {
            const imp = importanceConfig[insight.importance] ?? importanceConfig.low
            const cat = categoryConfig[insight.category] ?? categoryConfig.general

            return (
              <div
                key={index}
                className={`bg-white rounded-lg border border-gray-200 border-l-4 ${imp.border} p-5 hover:shadow-md transition-all duration-200 shadow-sm`}
              >
                <div className="flex items-start gap-4">
                  {/* Category icon */}
                  <div
                    className="flex-shrink-0 w-9 h-9 rounded-lg flex items-center justify-center mt-0.5"
                    style={{ background: cat.bg, color: cat.color }}
                  >
                    {cat.icon}
                  </div>

                  <div className="flex-1 min-w-0">
                    <div className="flex items-start justify-between mb-2">
                      <h3 className="text-sm font-bold text-bms-gray-darkest leading-snug">
                        {insight.title}
                      </h3>
                      <div className="flex items-center gap-2 ml-3 flex-shrink-0">
                        <span className={`rounded-full px-2 py-0.5 text-[10px] font-semibold ${imp.badge}`}>
                          {insight.importance}
                        </span>
                        <span
                          className="rounded-full px-2 py-0.5 text-[10px] font-semibold"
                          style={{ background: cat.bg, color: cat.color }}
                        >
                          {insight.category}
                        </span>
                      </div>
                    </div>
                    <p className="text-sm text-bms-gray-dark leading-relaxed">
                      {insight.description}
                    </p>
                    {insight.supporting_data && (
                      <div className="mt-3 bg-bms-gray-lightest rounded-lg p-3 text-xs text-bms-gray-dark font-mono border border-gray-200">
                        {insight.supporting_data}
                      </div>
                    )}
                  </div>
                </div>
              </div>
            )
          })}
        </div>
      )}

      {!results.summary && insights.length === 0 && (
        <div className="bg-white rounded-lg border border-gray-200 p-6 shadow-sm">
          <p className="text-bms-gray text-sm">No insights available.</p>
        </div>
      )}
    </div>
  )
}

export { InsightsResults }
export default InsightsResults
