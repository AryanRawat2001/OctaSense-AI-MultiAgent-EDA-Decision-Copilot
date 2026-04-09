import React from 'react'
import ReactMarkdown from 'react-markdown'
import { FileSpreadsheet, Download } from 'lucide-react'
import { usePipelineStore } from '../../store/pipelineStore'
import type { StepResults } from '../../types'

interface ReportResultsProps {
  results: StepResults
}

const ReportResults: React.FC<ReportResultsProps> = ({ results }) => {
  const sessionId = usePipelineStore((s) => s.sessionId)

  const handleDownloadExcel = () => {
    if (!sessionId) return
    // Direct download from API
    window.open(`/api/pipeline/report/${sessionId}`, '_blank')
  }

  const reportContent = results.full_report ?? results.summary

  return (
    <div className="space-y-6 font-bms">
      {/* Download card */}
      <div className="rounded-lg overflow-hidden border border-gray-200 shadow-sm">
        <div className="h-1" style={{ background: 'linear-gradient(90deg, #3BB89E, #00B5CE, #BE2BBB)' }} />
        <div className="p-6 bg-gradient-to-br from-emerald-50/30 to-purple-50/20">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <div className="flex items-center justify-center w-12 h-12 rounded-lg" style={{ background: 'linear-gradient(135deg, #3BB89E, #00B5CE)' }}>
                <FileSpreadsheet className="w-6 h-6 text-white" />
              </div>
              <div>
                <h2 className="text-lg font-bold text-bms-gray-darkest">Analysis Report</h2>
                <p className="text-xs text-bms-gray-dark">
                  Excel workbook with Executive Summary, Insights, Models, Feature Engineering, and Data Profile
                </p>
              </div>
            </div>
            <button
              onClick={handleDownloadExcel}
              className="inline-flex items-center gap-2 px-5 py-2.5 text-sm font-semibold text-white rounded-lg cursor-pointer hover:scale-[1.02] active:scale-[0.98] transition-all shadow-md"
              style={{ background: 'linear-gradient(135deg, #3BB89E, #00B5CE)' }}
            >
              <Download className="w-4 h-4" />
              Download Excel Report
            </button>
          </div>
        </div>
      </div>

      {/* Markdown preview */}
      {reportContent && (
        <div className="bg-white rounded-lg border border-gray-200 p-6 shadow-sm">
          <h3 className="text-sm font-bold text-bms-gray-darkest mb-3">Report Preview</h3>
          <div className="border-t border-gray-200 pt-4">
            <div className="prose prose-sm max-w-none text-bms-gray-dark leading-relaxed
              prose-headings:text-bms-gray-darkest prose-headings:font-bold
              prose-h2:text-base prose-h2:mt-6 prose-h2:mb-2
              prose-strong:text-bms-gray-darkest
              prose-code:text-bms-purple prose-code:bg-purple-50 prose-code:px-1 prose-code:rounded prose-code:text-xs
              prose-li:text-bms-gray-dark
            ">
              <ReactMarkdown>{reportContent}</ReactMarkdown>
            </div>
          </div>
        </div>
      )}

      {!reportContent && (
        <div className="bg-white rounded-lg border border-gray-200 p-6">
          <p className="text-bms-gray text-sm">No report available yet.</p>
        </div>
      )}
    </div>
  )
}

export { ReportResults }
export default ReportResults
