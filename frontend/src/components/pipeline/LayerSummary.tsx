import { usePipelineStore } from '../../store/pipelineStore'
import { BarChart3, Lightbulb, AlertTriangle, Wrench, Cpu, Briefcase, FileText, Database } from 'lucide-react'

/**
 * Live layer dashboard — shows accumulating stats from completed agents.
 * Gives users something valuable to look at while the pipeline runs.
 */
export function LayerSummary() {
  const steps = usePipelineStore((s) => s.steps)

  const profiler = steps.data_profiler
  const eda = steps.eda
  const insights = steps.insights
  const anomaly = steps.anomaly_detection
  const feature = steps.feature_engineer
  const model = steps.model_recommender
  const business = steps.business_interpreter
  const report = steps.reporter

  // Extract quick stats from completed steps
  const chartCount = eda?.results?.visualizations?.length ?? 0
  const insightCount = insights?.results?.insights?.length ?? 0
  const highInsights = insights?.results?.insights?.filter((i: any) => i.importance === 'high')?.length ?? 0
  const anomalyCount = anomaly?.results?.anomalies?.length ?? 0
  const criticalAnomalies = anomaly?.results?.anomalies?.filter((a: any) => a.severity === 'critical')?.length ?? 0
  const suggestionCount = feature?.results?.suggestions?.length ?? 0
  const modelCount = model?.results?.recommendations?.length ?? 0
  const findingCount = business?.results?.key_findings?.length ?? 0
  const topModel = model?.results?.recommendations?.[0]?.model_name ?? null

  // Count completed steps
  const completedCount = Object.values(steps).filter(s => s.status === 'completed').length
  if (completedCount === 0) return null

  return (
    <div className="bg-white rounded-lg border border-gray-200 shadow-sm overflow-hidden font-bms">
      {/* Colorful gradient top bar */}
      <div className="h-1" style={{ background: 'linear-gradient(90deg, #BE2BBB, #00B5CE, #3BB89E, #C49A6C)' }} />

      <div className="p-4">
        <div className="flex items-center gap-2 mb-3">
          <BarChart3 className="w-4 h-4 text-bms-purple" />
          <span className="text-xs font-bold uppercase tracking-wider text-bms-gray-dark">
            Live Findings — {completedCount}/8 Agents Complete
          </span>
        </div>

        <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
          {/* EDA Layer stats */}
          {profiler?.status === 'completed' && (
            <StatCard
              icon={<Database className="w-4 h-4" />}
              label="Profiled"
              value="Done"
              color="#BE2BBB"
              detail="Schema, types, quality"
            />
          )}

          {eda?.status === 'completed' && chartCount > 0 && (
            <StatCard
              icon={<BarChart3 className="w-4 h-4" />}
              label="Charts"
              value={String(chartCount)}
              color="#8B5CF6"
              detail="Interactive visualizations"
            />
          )}

          {insights?.status === 'completed' && insightCount > 0 && (
            <StatCard
              icon={<Lightbulb className="w-4 h-4" />}
              label="Insights"
              value={String(insightCount)}
              color="#F59E0B"
              detail={highInsights > 0 ? `${highInsights} high priority` : 'Patterns found'}
            />
          )}

          {anomaly?.status === 'completed' && (
            <StatCard
              icon={<AlertTriangle className="w-4 h-4" />}
              label="Anomalies"
              value={String(anomalyCount)}
              color={criticalAnomalies > 0 ? '#EF4444' : '#3BB89E'}
              detail={criticalAnomalies > 0 ? `${criticalAnomalies} critical` : anomalyCount > 0 ? 'Worth reviewing' : 'Data looks clean'}
            />
          )}

          {/* Decision Copilot stats */}
          {feature?.status === 'completed' && suggestionCount > 0 && (
            <StatCard
              icon={<Wrench className="w-4 h-4" />}
              label="Suggestions"
              value={String(suggestionCount)}
              color="#00B5CE"
              detail="Feature transforms"
            />
          )}

          {model?.status === 'completed' && modelCount > 0 && (
            <StatCard
              icon={<Cpu className="w-4 h-4" />}
              label="Top Model"
              value={topModel ?? `${modelCount} models`}
              color="#6366F1"
              detail={`${modelCount} models ranked`}
              isText
            />
          )}

          {business?.status === 'completed' && findingCount > 0 && (
            <StatCard
              icon={<Briefcase className="w-4 h-4" />}
              label="Business Findings"
              value={String(findingCount)}
              color="#D97B5A"
              detail="Actionable insights"
            />
          )}

          {report?.status === 'completed' && (
            <StatCard
              icon={<FileText className="w-4 h-4" />}
              label="Report"
              value="Ready"
              color="#3BB89E"
              detail="Download available"
            />
          )}
        </div>
      </div>
    </div>
  )
}

function StatCard({
  icon,
  label,
  value,
  color,
  detail,
  isText = false,
}: {
  icon: React.ReactNode
  label: string
  value: string
  color: string
  detail: string
  isText?: boolean
}) {
  return (
    <div
      className="rounded-lg p-3 border transition-all duration-300 animate-fade-in hover:shadow-md cursor-default"
      style={{ borderColor: `${color}20`, background: `${color}08` }}
    >
      <div className="flex items-center gap-2 mb-1.5">
        <span style={{ color }}>{icon}</span>
        <span className="text-[10px] font-semibold uppercase tracking-wider text-bms-gray">{label}</span>
      </div>
      <div
        className={`font-bold ${isText ? 'text-sm' : 'text-2xl'} leading-tight`}
        style={{ color }}
      >
        {value}
      </div>
      <div className="text-[11px] text-bms-gray-dark mt-0.5">{detail}</div>
    </div>
  )
}
