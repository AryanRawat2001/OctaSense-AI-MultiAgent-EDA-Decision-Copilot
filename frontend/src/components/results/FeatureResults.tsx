import React from 'react'
import ReactMarkdown from 'react-markdown'
import { CopyButton } from '../shared/CopyButton'
import type { StepResults } from '../../types'

interface FeatureResultsProps {
  results: StepResults
}

const priorityBadge = (priority: string) => {
  const styles: Record<string, string> = {
    high: 'bg-bms-sienna-1/10 text-bms-sienna-1',
    medium: 'bg-bms-amber-2/10 text-bms-amber-2',
    low: 'bg-bms-mint-2/10 text-bms-mint-2',
  }
  return (
    <span
      className={`rounded-full px-2.5 py-0.5 text-xs font-medium ${
        styles[priority] ?? 'bg-bms-gray-light text-bms-gray'
      }`}
    >
      {priority}
    </span>
  )
}

const categoryBadge = (category: string) => (
  <span className="rounded-full px-2.5 py-0.5 text-xs font-medium bg-bms-purple/10 text-bms-purple">
    {category}
  </span>
)


const FeatureResults: React.FC<FeatureResultsProps> = ({ results }) => {
  const suggestions = results.suggestions ?? []

  // Group suggestions by category
  const grouped = suggestions.reduce<Record<string, typeof suggestions>>((acc, s) => {
    const cat = s.category || 'Other'
    if (!acc[cat]) acc[cat] = []
    acc[cat].push(s)
    return acc
  }, {})

  return (
    <div className="space-y-6 font-bms">
      {results.summary && (
        <div className="bg-white rounded-lg border border-bms-gray-light p-6 shadow-sm">
          <div className="flex items-center gap-3 mb-4">
            <div className="flex items-center justify-center w-10 h-10 rounded-lg bg-bms-mint-2/10">
              <svg className="w-5 h-5 text-bms-mint-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M19.428 15.428a2 2 0 00-1.022-.547l-2.387-.477a6 6 0 00-3.86.517l-.318.158a6 6 0 01-3.86.517L6.05 15.21a2 2 0 00-1.806.547M8 4h8l-1 1v5.172a2 2 0 00.586 1.414l5 5c1.26 1.26.367 3.414-1.415 3.414H4.828c-1.782 0-2.674-2.154-1.414-3.414l5-5A2 2 0 009 10.172V5L8 4z" />
              </svg>
            </div>
            <h2 className="text-lg font-semibold text-bms-gray-darkest">Feature Engineering</h2>
            {suggestions.length > 0 && (
              <span className="rounded-full px-2.5 py-0.5 text-xs font-medium bg-bms-mint-2/10 text-bms-mint-2 ml-auto">
                {suggestions.length} Suggestions
              </span>
            )}
          </div>
          <div className="border-t border-bms-gray-light my-4" />
          <div className="prose prose-sm max-w-none text-bms-gray-dark">
            <ReactMarkdown>{results.summary}</ReactMarkdown>
          </div>
        </div>
      )}

      {Object.entries(grouped).map(([category, items]) => (
        <div key={category} className="space-y-4">
          <h3 className="text-lg font-semibold text-bms-gray-darkest flex items-center gap-2">
            <span className="w-1.5 h-1.5 rounded-full bg-bms-purple" />
            {category}
          </h3>
          {items.map((suggestion, index) => (
            <div
              key={index}
              className="bg-white rounded-lg border border-bms-gray-light p-6 hover:border-bms-gray transition-colors duration-200 shadow-sm"
            >
              <div className="flex items-start justify-between mb-3">
                <h3 className="text-base font-semibold text-bms-gray-darkest leading-snug">
                  {suggestion.title}
                </h3>
                <div className="flex items-center gap-2 ml-4 flex-shrink-0">
                  {priorityBadge(suggestion.priority)}
                  {categoryBadge(suggestion.category)}
                </div>
              </div>
              <p className="text-bms-gray-dark text-sm leading-relaxed mb-4">
                {suggestion.description}
              </p>
              {suggestion.python_code && (
                <div className="relative">
                  <CopyButton text={suggestion.python_code} />
                  <pre className="bg-bms-gray-light rounded-lg p-4 overflow-x-auto border border-bms-gray-light">
                    <code className="text-sm text-bms-gray-darkest font-mono leading-relaxed">
                      {suggestion.python_code}
                    </code>
                  </pre>
                </div>
              )}
            </div>
          ))}
        </div>
      ))}

      {!results.summary && suggestions.length === 0 && (
        <div className="bg-white rounded-lg border border-bms-gray-light p-6 shadow-sm">
          <p className="text-bms-gray text-sm">No feature suggestions available.</p>
        </div>
      )}
    </div>
  )
}

export { FeatureResults }
export default FeatureResults
