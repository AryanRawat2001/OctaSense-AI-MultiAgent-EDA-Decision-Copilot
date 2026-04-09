import React from 'react'
import ReactMarkdown from 'react-markdown'
import PlotlyChart from '../shared/PlotlyChart'
import type { StepResults } from '../../types'

interface EDAResultsProps {
  results: StepResults
}

const EDAResults: React.FC<EDAResultsProps> = ({ results }) => {
  const visualizations = results.visualizations ?? []

  return (
    <div className="space-y-6 font-bms">
      {results.summary && (
        <div className="rounded-lg p-6 border border-purple-200" style={{ background: 'linear-gradient(135deg, rgba(190,43,187,0.06) 0%, rgba(0,181,206,0.06) 100%)' }}>
          <div className="flex items-center justify-between mb-4">
            <div className="flex items-center gap-3">
              <div className="flex items-center justify-center w-10 h-10 rounded-lg bg-bms-purple/10 border border-bms-purple/20">
                <svg className="w-5 h-5 text-bms-purple" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
                </svg>
              </div>
              <h2 className="text-lg font-semibold text-bms-gray-darkest">Exploratory Data Analysis</h2>
            </div>
            {visualizations.length > 0 && (
              <span className="rounded-full px-3 py-1 text-xs font-semibold text-white" style={{ background: 'linear-gradient(135deg, #BE2BBB, #00B5CE)' }}>
                {visualizations.length} Charts
              </span>
            )}
          </div>
          <div className="prose prose-sm max-w-none text-bms-gray-dark">
            <ReactMarkdown>{results.summary}</ReactMarkdown>
          </div>
        </div>
      )}

      {visualizations.length > 0 && (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {visualizations.map((viz, index) => (
            <div
              key={index}
              className="bg-white rounded-lg border border-bms-gray-light p-6 hover:border-bms-gray transition-colors duration-200 shadow-sm"
            >
              <h3 className="text-sm font-semibold text-bms-gray-darkest mb-4 truncate" title={viz.title}>
                {viz.title}
              </h3>
              <div className="border-t border-bms-gray-light mb-4" />
              <div style={{ minHeight: '320px' }}>
                <PlotlyChart plotlyJson={viz.plotly_json} />
              </div>
            </div>
          ))}
        </div>
      )}

      {!results.summary && visualizations.length === 0 && (
        <div className="bg-white rounded-lg border border-bms-gray-light p-6 shadow-sm">
          <p className="text-bms-gray text-sm">No EDA results available.</p>
        </div>
      )}
    </div>
  )
}

export { EDAResults }
export default EDAResults
