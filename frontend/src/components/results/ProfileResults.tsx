import React from 'react'
import ReactMarkdown from 'react-markdown'
import type { StepResults } from '../../types'

interface ProfileResultsProps {
  results: StepResults
}

const ProfileResults: React.FC<ProfileResultsProps> = ({ results }) => {
  return (
    <div className="space-y-6 font-bms">
      {results.summary ? (
        <div className="rounded-lg overflow-hidden border border-gray-200 shadow-sm">
          {/* Colorful gradient top bar */}
          <div className="h-1" style={{ background: 'linear-gradient(90deg, #BE2BBB, #8B5CF6, #00B5CE)' }} />
          <div className="p-6 bg-gradient-to-br from-purple-50/40 to-white">
            <div className="flex items-center gap-3 mb-5">
              <div className="flex items-center justify-center w-10 h-10 rounded-lg" style={{ background: 'linear-gradient(135deg, #BE2BBB, #8B5CF6)' }}>
                <svg className="w-5 h-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M4 7v10c0 2 1 3 3 3h10c2 0 3-1 3-3V7c0-2-1-3-3-3H7C5 4 4 5 4 7z" />
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M9 2v3M15 2v3M9 14h6M9 11h3" />
                </svg>
              </div>
              <div>
                <h2 className="text-lg font-bold text-bms-gray-darkest">Data Profile</h2>
                <p className="text-xs text-bms-gray-dark">Schema, types, quality assessment, target recommendation</p>
              </div>
            </div>
            <div className="prose prose-sm max-w-none text-bms-gray-dark leading-relaxed
              prose-headings:text-bms-gray-darkest prose-headings:font-bold
              prose-h3:text-sm prose-h3:uppercase prose-h3:tracking-wider prose-h3:text-bms-purple
              prose-strong:text-bms-gray-darkest
              prose-code:text-bms-purple prose-code:bg-purple-50 prose-code:px-1.5 prose-code:py-0.5 prose-code:rounded prose-code:text-xs
              prose-li:marker:text-bms-purple
              prose-table:text-sm prose-th:bg-bms-gray-light prose-th:text-bms-gray-darkest prose-td:border-gray-200
            ">
              <ReactMarkdown>{results.summary}</ReactMarkdown>
            </div>
          </div>
        </div>
      ) : (
        <div className="bg-white rounded-lg border border-gray-200 p-6">
          <p className="text-bms-gray text-sm">No profiling summary available.</p>
        </div>
      )}
    </div>
  )
}

export { ProfileResults }
export default ProfileResults
