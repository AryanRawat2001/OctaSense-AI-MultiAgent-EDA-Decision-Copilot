import { useEffect, useRef } from 'react'
import ReactMarkdown from 'react-markdown'
import { BrainCircuit } from 'lucide-react'

interface AgentThinkingProps {
  text: string
  isActive: boolean
}

export function AgentThinking({ text, isActive }: AgentThinkingProps) {
  const containerRef = useRef<HTMLDivElement>(null)

  // Auto-scroll to bottom when new text arrives
  useEffect(() => {
    if (containerRef.current && isActive) {
      containerRef.current.scrollTop = containerRef.current.scrollHeight
    }
  }, [text, isActive])

  return (
    <div className="space-y-3 font-bms">
      <div className="flex items-center gap-2 text-sm font-medium text-bms-purple">
        <BrainCircuit className="w-4 h-4 text-bms-purple" />
        <span>Agent Reasoning</span>
        {isActive && (
          <span className="inline-flex items-center gap-0.5 ml-1 text-bms-purple">
            <span className="w-1.5 h-1.5 rounded-full bg-bms-purple animate-dot-1" />
            <span className="w-1.5 h-1.5 rounded-full bg-bms-purple animate-dot-2" />
            <span className="w-1.5 h-1.5 rounded-full bg-bms-purple animate-dot-3" />
          </span>
        )}
      </div>
      {text && (
        <div
          ref={containerRef}
          className="border-l-2 border-bms-purple/40 bg-bms-gray-lightest rounded-r-lg p-4 max-h-[500px] overflow-y-auto text-sm text-bms-gray-darkest prose prose-sm max-w-none leading-relaxed animate-fade-in prose-code:bg-bms-gray-light prose-pre:bg-bms-gray-light"
        >
          <ReactMarkdown>{text}</ReactMarkdown>
        </div>
      )}
    </div>
  )
}
