import React from 'react'
import ReactMarkdown from 'react-markdown'
import { CopyButton } from '../shared/CopyButton'
import type { StepResults } from '../../types'

interface RecommendResultsProps {
  results: StepResults
}

const rankColors = [
  'bg-bms-purple text-white',
  'bg-bms-gray text-white',
  'bg-bms-gray-dark text-white',
]

const rankLabels = ['1st', '2nd', '3rd']

const RecommendResults: React.FC<RecommendResultsProps> = ({ results }) => {
  const recommendations = results.recommendations ?? []

  return (
    <div className="space-y-6 font-bms">
      {results.summary && (
        <div className="bg-white rounded-lg border border-bms-gray-light p-6 shadow-sm">
          <div className="flex items-center gap-3 mb-4">
            <div className="flex items-center justify-center w-10 h-10 rounded-lg bg-bms-aqua-1/10">
              <svg className="w-5 h-5 text-bms-aqua-1" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M9.75 17L9 20l-1 1h8l-1-1-.75-3M3 13h18M5 17h14a2 2 0 002-2V5a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z" />
              </svg>
            </div>
            <h2 className="text-lg font-semibold text-bms-gray-darkest">Model Recommendations</h2>
          </div>
          <div className="border-t border-bms-gray-light my-4" />
          <div className="prose prose-sm max-w-none text-bms-gray-dark">
            <ReactMarkdown>{results.summary}</ReactMarkdown>
          </div>
        </div>
      )}

      {recommendations.length > 0 && (
        <div className="space-y-4">
          {recommendations.map((rec, index) => (
            <div
              key={index}
              className="bg-white rounded-lg border border-bms-gray-light p-6 hover:border-bms-gray transition-colors duration-200 shadow-sm"
            >
              <div className="flex items-start gap-4 mb-4">
                <div
                  className={`flex-shrink-0 w-14 h-14 rounded-lg ${
                    rankColors[rec.rank - 1] ?? 'bg-bms-aqua-1 text-white'
                  } flex flex-col items-center justify-center shadow-sm`}
                >
                  <span className="font-bold text-lg leading-none">
                    {rec.rank}
                  </span>
                  <span className="text-white/70 text-[10px] font-medium">
                    {rankLabels[rec.rank - 1] ?? 'Pick'}
                  </span>
                </div>
                <div className="flex-1 min-w-0">
                  <h3 className="text-lg font-semibold text-bms-gray-darkest">
                    {rec.model_name}
                  </h3>
                  <p className="text-bms-gray-dark text-sm leading-relaxed mt-1">
                    {rec.reasoning}
                  </p>
                </div>
              </div>

              {(rec.expected_performance || rec.caveats) && (
                <div className="grid grid-cols-1 md:grid-cols-2 gap-3 mb-4">
                  {rec.expected_performance && (
                    <div className="bg-bms-mint-2/10 border border-bms-mint-2/20 rounded-lg px-4 py-3">
                      <span className="text-bms-mint-2 text-xs font-semibold uppercase tracking-wider">Expected Performance</span>
                      <p className="text-bms-gray-dark text-sm mt-1">{rec.expected_performance}</p>
                    </div>
                  )}
                  {rec.caveats && (
                    <div className="bg-bms-amber-2/10 border border-bms-amber-2/20 rounded-lg px-4 py-3">
                      <span className="text-bms-amber-2 text-xs font-semibold uppercase tracking-wider">Caveats</span>
                      <p className="text-bms-gray-dark text-sm mt-1">{rec.caveats}</p>
                    </div>
                  )}
                </div>
              )}

              {rec.python_code && (
                <div className="relative">
                  <CopyButton text={rec.python_code} />
                  <pre className="bg-bms-gray-light rounded-lg p-4 overflow-x-auto border border-bms-gray-light">
                    <code className="text-sm text-bms-gray-darkest font-mono leading-relaxed">
                      {rec.python_code}
                    </code>
                  </pre>
                </div>
              )}
            </div>
          ))}
        </div>
      )}

      {results.evaluation_code && (
        <>
          <div className="border-t border-bms-gray-light my-6" />
          <div className="bg-white rounded-lg border border-bms-gray-light p-6 shadow-sm">
            <h3 className="text-lg font-semibold text-bms-gray-darkest mb-2">
              Model Comparison Code
            </h3>
            <p className="text-sm text-bms-gray mb-4">
              Run this code to evaluate and compare all recommended models side by side.
            </p>
            <div className="relative">
              <CopyButton text={results.evaluation_code} />
              <pre className="bg-bms-gray-light rounded-lg p-4 overflow-x-auto border border-bms-gray-light">
                <code className="text-sm text-bms-gray-darkest font-mono leading-relaxed">
                  {results.evaluation_code}
                </code>
              </pre>
            </div>
          </div>
        </>
      )}

      {!results.summary && recommendations.length === 0 && (
        <div className="bg-white rounded-lg border border-bms-gray-light p-6 shadow-sm">
          <p className="text-bms-gray text-sm">No model recommendations available.</p>
        </div>
      )}
    </div>
  )
}

export { RecommendResults }
export default RecommendResults
