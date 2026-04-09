import React from 'react'
import ReactMarkdown from 'react-markdown'
import { Briefcase, Target, ShieldAlert, Gauge, ArrowRight, TrendingUp } from 'lucide-react'
import DataTable from '../shared/DataTable'
import type { StepResults } from '../../types'

interface BusinessResultsProps {
  results: StepResults
}

const priorityConfig: Record<string, { badge: string; dot: string }> = {
  high: { badge: 'bg-red-50 text-red-700 border border-red-200', dot: 'bg-red-500' },
  medium: { badge: 'bg-amber-50 text-amber-700 border border-amber-200', dot: 'bg-amber-500' },
  low: { badge: 'bg-emerald-50 text-emerald-700 border border-emerald-200', dot: 'bg-emerald-500' },
}

const BusinessResults: React.FC<BusinessResultsProps> = ({ results }) => {
  const keyFindings = results.key_findings ?? []
  const risks = results.risks_and_concerns ?? []
  const kpis = results.suggested_kpis ?? []
  const nextSteps = results.next_steps ?? []

  return (
    <div className="space-y-8 font-bms">
      {/* Executive Summary — hero card */}
      {results.executive_summary && (
        <div className="rounded-lg overflow-hidden border border-gray-200 shadow-sm">
          <div className="h-1" style={{ background: 'linear-gradient(90deg, #D97B5A, #BE2BBB, #00B5CE)' }} />
          <div className="p-6 bg-gradient-to-br from-purple-50/30 to-orange-50/20">
            <div className="flex items-center gap-3 mb-4">
              <div className="flex items-center justify-center w-10 h-10 rounded-lg" style={{ background: 'linear-gradient(135deg, #D97B5A, #BE2BBB)' }}>
                <Briefcase className="w-5 h-5 text-white" />
              </div>
              <div>
                <h2 className="text-lg font-bold text-bms-gray-darkest">Executive Summary</h2>
                <p className="text-xs text-bms-gray-dark">Business interpretation of all findings</p>
              </div>
            </div>
            <div className="prose prose-sm max-w-none text-bms-gray-darkest leading-relaxed prose-strong:text-bms-gray-darkest prose-p:mb-3">
              <ReactMarkdown>{results.executive_summary}</ReactMarkdown>
            </div>
          </div>
        </div>
      )}

      {/* Key Findings — visual cards with impact + action */}
      {keyFindings.length > 0 && (
        <div>
          <div className="flex items-center gap-2 mb-4">
            <Target className="w-5 h-5 text-bms-purple" />
            <h2 className="text-lg font-bold text-bms-gray-darkest">Key Findings</h2>
            <span className="ml-auto text-xs font-semibold text-white rounded-full px-2.5 py-0.5" style={{ background: 'linear-gradient(135deg, #BE2BBB, #00B5CE)' }}>
              {keyFindings.length} findings
            </span>
          </div>
          <div className="space-y-4">
            {keyFindings.map((item, index) => {
              const p = priorityConfig[item.priority] ?? priorityConfig.low
              return (
                <div
                  key={index}
                  className="bg-white rounded-lg border border-gray-200 overflow-hidden hover:shadow-md transition-all duration-200 shadow-sm"
                >
                  <div className="flex items-start gap-4 p-5">
                    <div className={`w-2 h-2 rounded-full mt-2 flex-shrink-0 ${p.dot}`} />
                    <div className="flex-1">
                      <div className="flex items-start justify-between mb-3">
                        <h3 className="text-sm font-bold text-bms-gray-darkest leading-snug">{item.finding}</h3>
                        <span className={`rounded-full px-2 py-0.5 text-[10px] font-semibold ml-3 flex-shrink-0 ${p.badge}`}>
                          {item.priority}
                        </span>
                      </div>
                      <div className="grid grid-cols-1 md:grid-cols-2 gap-3 text-sm">
                        <div className="rounded-lg p-3.5" style={{ background: '#00B5CE10', borderLeft: '3px solid #00B5CE' }}>
                          <span className="text-[10px] font-bold uppercase tracking-wider" style={{ color: '#00B5CE' }}>Business Impact</span>
                          <p className="mt-1.5 text-bms-gray-dark leading-relaxed text-xs">{item.business_impact}</p>
                        </div>
                        <div className="rounded-lg p-3.5" style={{ background: '#3BB89E10', borderLeft: '3px solid #3BB89E' }}>
                          <span className="text-[10px] font-bold uppercase tracking-wider" style={{ color: '#3BB89E' }}>Recommended Action</span>
                          <p className="mt-1.5 text-bms-gray-dark leading-relaxed text-xs">{item.recommended_action}</p>
                        </div>
                      </div>
                    </div>
                  </div>
                </div>
              )
            })}
          </div>
        </div>
      )}

      {/* Risks — color-coded severity */}
      {risks.length > 0 && (
        <div className="rounded-lg overflow-hidden border border-red-200 shadow-sm">
          <div className="h-1 bg-gradient-to-r from-red-500 via-amber-500 to-amber-300" />
          <div className="p-5 bg-red-50/30">
            <div className="flex items-center gap-2 mb-4">
              <ShieldAlert className="w-5 h-5 text-red-600" />
              <h2 className="text-base font-bold text-bms-gray-darkest">Risks & Concerns</h2>
            </div>
            <div className="space-y-3">
              {risks.map((risk, index) => {
                const s = priorityConfig[risk.severity] ?? priorityConfig.low
                return (
                  <div key={index} className="flex items-start gap-3 p-3.5 bg-white rounded-lg border border-gray-200">
                    <span className={`rounded-full px-2 py-0.5 text-[10px] font-semibold mt-0.5 flex-shrink-0 ${s.badge}`}>
                      {risk.severity}
                    </span>
                    <div className="text-xs">
                      <p className="font-bold text-bms-gray-darkest">{risk.risk}</p>
                      <p className="text-bms-gray-dark mt-1 leading-relaxed">
                        <span className="font-semibold text-bms-mint-2">Mitigation:</span> {risk.mitigation}
                      </p>
                    </div>
                  </div>
                )
              })}
            </div>
          </div>
        </div>
      )}

      {/* KPIs — clean table with color header */}
      {kpis.length > 0 && (
        <div className="rounded-lg overflow-hidden border border-gray-200 shadow-sm">
          <div className="h-1" style={{ background: 'linear-gradient(90deg, #6366F1, #00B5CE)' }} />
          <div className="p-5">
            <div className="flex items-center gap-2 mb-4">
              <Gauge className="w-5 h-5 text-indigo-500" />
              <h2 className="text-base font-bold text-bms-gray-darkest">Suggested KPIs</h2>
            </div>
            <div className="overflow-hidden rounded-lg border border-gray-200">
              <DataTable
                headers={['KPI', 'Description', 'Current Value', 'Target']}
                rows={kpis.map((kpi) => [kpi.kpi_name, kpi.description, kpi.current_value, kpi.target])}
              />
            </div>
          </div>
        </div>
      )}

      {/* Next Steps — numbered action items */}
      {nextSteps.length > 0 && (
        <div className="rounded-lg overflow-hidden border border-gray-200 shadow-sm">
          <div className="h-1" style={{ background: 'linear-gradient(90deg, #3BB89E, #00B5CE)' }} />
          <div className="p-5">
            <div className="flex items-center gap-2 mb-4">
              <ArrowRight className="w-5 h-5 text-bms-mint-2" />
              <h2 className="text-base font-bold text-bms-gray-darkest">Next Steps</h2>
            </div>
            <div className="space-y-2.5">
              {nextSteps.map((step, index) => (
                <div key={index} className="flex items-start gap-3 p-3 rounded-lg hover:bg-bms-gray-lightest transition-colors">
                  <span
                    className="flex-shrink-0 w-6 h-6 rounded-full text-white text-[10px] font-bold flex items-center justify-center"
                    style={{ background: `hsl(${160 + index * 20}, 60%, 45%)` }}
                  >
                    {index + 1}
                  </span>
                  <p className="text-sm text-bms-gray-dark leading-relaxed">{step}</p>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}

      {!results.executive_summary && keyFindings.length === 0 && (
        <div className="bg-white rounded-lg border border-gray-200 p-6 shadow-sm">
          <p className="text-bms-gray text-sm">No business analysis available.</p>
        </div>
      )}
    </div>
  )
}

export { BusinessResults }
export default BusinessResults
