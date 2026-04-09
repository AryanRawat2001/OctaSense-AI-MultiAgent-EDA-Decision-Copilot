import React from 'react'
import ReactMarkdown from 'react-markdown'
import PlotlyChart from '../shared/PlotlyChart'
import type { StepResults } from '../../types'

interface AnomalyResultsProps {
  results: StepResults
}

const severityBorderColor: Record<string, string> = {
  critical: 'border-l-bms-sienna-1',
  warning: 'border-l-bms-peach-2',
  info: 'border-l-bms-aqua-1',
}

const severityBadge = (severity: string) => {
  const styles: Record<string, string> = {
    critical: 'bg-bms-sienna-1/10 text-bms-sienna-1',
    warning: 'bg-bms-peach-2/10 text-bms-peach-2',
    info: 'bg-bms-aqua-1/10 text-bms-aqua-1',
  }
  return (
    <span
      className={`rounded-full px-2.5 py-0.5 text-xs font-medium ${
        styles[severity] ?? 'bg-bms-gray-light text-bms-gray'
      }`}
    >
      {severity}
    </span>
  )
}

const recommendationBadge = (rec: string) => {
  const styles: Record<string, string> = {
    investigate: 'bg-bms-purple/10 text-bms-purple',
    remove: 'bg-bms-sienna-1/10 text-bms-sienna-1',
    correct: 'bg-bms-amber-2/10 text-bms-amber-2',
    monitor: 'bg-bms-aqua-1/10 text-bms-aqua-1',
  }
  return (
    <span
      className={`rounded-full px-2.5 py-0.5 text-xs font-medium ${
        styles[rec] ?? 'bg-bms-gray-light text-bms-gray'
      }`}
    >
      {rec}
    </span>
  )
}

const AnomalyResults: React.FC<AnomalyResultsProps> = ({ results }) => {
  const anomalies = results.anomalies ?? []
  const visualizations = results.visualizations ?? []

  return (
    <div className="space-y-6 font-bms">
      {results.summary && (
        <div className="bg-white rounded-lg border border-bms-gray-light p-6 shadow-sm">
          <div className="flex items-center gap-3 mb-4">
            <div className="flex items-center justify-center w-10 h-10 rounded-lg bg-bms-sienna-1/10">
              <svg className="w-5 h-5 text-bms-sienna-1" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
              </svg>
            </div>
            <h2 className="text-lg font-semibold text-bms-gray-darkest">Anomaly Detection</h2>
            {anomalies.length > 0 && (
              <span className="rounded-full px-2.5 py-0.5 text-xs font-medium bg-bms-sienna-1/10 text-bms-sienna-1 ml-auto">
                {anomalies.length} {anomalies.length === 1 ? 'Anomaly' : 'Anomalies'} Found
              </span>
            )}
          </div>
          <div className="border-t border-bms-gray-light my-4" />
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

      {anomalies.length > 0 && (
        <div className="space-y-4">
          {anomalies.map((anomaly, index) => (
            <div
              key={index}
              className={`bg-white rounded-lg border border-bms-gray-light border-l-4 ${
                severityBorderColor[anomaly.severity] ?? 'border-l-bms-gray'
              } p-6 hover:border-bms-gray transition-colors duration-200 shadow-sm`}
            >
              <div className="flex items-start justify-between mb-3">
                <h3 className="text-base font-semibold text-bms-gray-darkest leading-snug">
                  {anomaly.title}
                </h3>
                <div className="flex items-center gap-2 ml-4 flex-shrink-0">
                  {severityBadge(anomaly.severity)}
                  {recommendationBadge(anomaly.recommendation)}
                </div>
              </div>
              <p className="text-bms-gray-dark text-sm leading-relaxed mb-3">
                {anomaly.description}
              </p>
              <div className="flex flex-wrap gap-4 text-xs text-bms-gray">
                {anomaly.affected_column && (
                  <span className="flex items-center gap-1">
                    <svg className="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 17V7m0 10a2 2 0 01-2 2H5a2 2 0 01-2-2V7a2 2 0 012-2h2a2 2 0 012 2m0 10a2 2 0 002 2h2a2 2 0 002-2M9 7a2 2 0 012-2h2a2 2 0 012 2m0 10V7" />
                    </svg>
                    Column: <span className="font-mono font-medium text-bms-gray-dark">{anomaly.affected_column}</span>
                  </span>
                )}
                {anomaly.affected_rows != null && (
                  <span className="flex items-center gap-1">
                    <svg className="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 6h16M4 10h16M4 14h16M4 18h16" />
                    </svg>
                    Affected rows: <span className="font-medium text-bms-gray-dark">{anomaly.affected_rows.toLocaleString()}</span>
                  </span>
                )}
              </div>
              {anomaly.details && (
                <>
                  <div className="border-t border-bms-gray-light my-4" />
                  <div className="bg-bms-gray-light rounded-lg p-4 text-sm text-bms-gray-dark font-mono border border-bms-gray-light">
                    {anomaly.details}
                  </div>
                </>
              )}
            </div>
          ))}
        </div>
      )}

      {!results.summary && visualizations.length === 0 && anomalies.length === 0 && (
        <div className="bg-white rounded-lg border border-bms-gray-light p-6 shadow-sm">
          <p className="text-bms-gray text-sm">No anomalies detected.</p>
        </div>
      )}
    </div>
  )
}

export { AnomalyResults }
export default AnomalyResults
