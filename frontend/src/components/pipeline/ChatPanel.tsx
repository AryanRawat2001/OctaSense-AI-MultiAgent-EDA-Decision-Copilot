import { useState, useRef, useEffect } from 'react'
import ReactMarkdown from 'react-markdown'
import { MessageCircle, Send, X, Minimize2 } from 'lucide-react'
import { usePipelineStore } from '../../store/pipelineStore'
import { sendChatMessage } from '../../api/client'

interface Message {
  role: 'user' | 'assistant'
  content: string
}

const SUGGESTED_QUESTIONS = [
  "What are the top 3 findings?",
  "Which model should I use and why?",
  "What are the biggest data quality issues?",
  "Summarize the business recommendations",
  "What features are most important?",
]

export function ChatPanel() {
  const sessionId = usePipelineStore((s) => s.sessionId)
  const pipelineComplete = usePipelineStore((s) => s.pipelineComplete)
  const steps = usePipelineStore((s) => s.steps)

  const [isOpen, setIsOpen] = useState(false)
  const [messages, setMessages] = useState<Message[]>([])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const messagesEndRef = useRef<HTMLDivElement>(null)

  // Show chat button once at least 4 agents are done
  const completedCount = Object.values(steps).filter(s => s.status === 'completed').length
  const showChat = completedCount >= 4

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  if (!showChat || !sessionId) return null

  const handleSend = async (text?: string) => {
    const msg = text || input.trim()
    if (!msg || loading) return

    setInput('')
    setMessages(prev => [...prev, { role: 'user', content: msg }])
    setLoading(true)

    try {
      const reply = await sendChatMessage(sessionId, msg)
      setMessages(prev => [...prev, { role: 'assistant', content: reply }])
    } catch {
      setMessages(prev => [...prev, { role: 'assistant', content: 'Sorry, I encountered an error. Please try again.' }])
    } finally {
      setLoading(false)
    }
  }

  if (!isOpen) {
    return (
      <button
        onClick={() => setIsOpen(true)}
        className="fixed bottom-6 right-6 z-50 flex items-center gap-2 px-4 py-3 rounded-full text-white font-semibold shadow-xl cursor-pointer hover:scale-105 active:scale-95 transition-all font-bms"
        style={{ background: 'linear-gradient(135deg, #BE2BBB, #00B5CE)' }}
      >
        <MessageCircle className="w-5 h-5" />
        Ask OctaSense AI
        {pipelineComplete && (
          <span className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse" />
        )}
      </button>
    )
  }

  return (
    <div className="fixed bottom-6 right-6 z-50 w-96 h-[520px] bg-white rounded-xl shadow-2xl border border-gray-200 flex flex-col overflow-hidden font-bms">
      {/* Header */}
      <div className="flex items-center justify-between px-4 py-3 text-white" style={{ background: 'linear-gradient(135deg, #BE2BBB, #00B5CE)' }}>
        <div className="flex items-center gap-2">
          <MessageCircle className="w-4 h-4" />
          <span className="font-semibold text-sm">OctaSense AI Chat</span>
          <span className="text-[10px] opacity-75">{completedCount}/8 agents</span>
        </div>
        <div className="flex items-center gap-1">
          <button onClick={() => setIsOpen(false)} className="p-1 hover:bg-white/20 rounded cursor-pointer">
            <Minimize2 className="w-4 h-4" />
          </button>
          <button onClick={() => { setIsOpen(false); setMessages([]) }} className="p-1 hover:bg-white/20 rounded cursor-pointer">
            <X className="w-4 h-4" />
          </button>
        </div>
      </div>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto px-4 py-3 space-y-3">
        {messages.length === 0 && (
          <div className="space-y-3">
            <p className="text-sm text-bms-gray-dark text-center mt-4 mb-4">
              Ask me anything about your analysis results
            </p>
            <div className="space-y-2">
              {SUGGESTED_QUESTIONS.map((q, i) => (
                <button
                  key={i}
                  onClick={() => handleSend(q)}
                  className="w-full text-left text-xs px-3 py-2 rounded-lg border border-gray-200 text-bms-gray-dark hover:bg-purple-50 hover:border-bms-purple/30 hover:text-bms-purple transition-colors cursor-pointer"
                >
                  {q}
                </button>
              ))}
            </div>
          </div>
        )}

        {messages.map((msg, i) => (
          <div key={i} className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>
            <div
              className={`max-w-[85%] rounded-xl px-3 py-2 text-sm ${
                msg.role === 'user'
                  ? 'bg-bms-purple text-white rounded-br-sm'
                  : 'bg-bms-gray-lightest text-bms-gray-darkest rounded-bl-sm border border-gray-200'
              }`}
            >
              {msg.role === 'assistant' ? (
                <div className="prose prose-sm max-w-none text-bms-gray-darkest prose-p:my-1 prose-li:my-0.5 prose-headings:my-1 prose-strong:text-bms-gray-darkest leading-relaxed">
                  <ReactMarkdown>{msg.content}</ReactMarkdown>
                </div>
              ) : (
                msg.content
              )}
            </div>
          </div>
        ))}

        {loading && (
          <div className="flex justify-start">
            <div className="bg-bms-gray-lightest rounded-xl px-4 py-2 border border-gray-200">
              <div className="flex items-center gap-1">
                <span className="w-1.5 h-1.5 rounded-full bg-bms-purple animate-dot-1" />
                <span className="w-1.5 h-1.5 rounded-full bg-bms-purple animate-dot-2" />
                <span className="w-1.5 h-1.5 rounded-full bg-bms-purple animate-dot-3" />
              </div>
            </div>
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* Input */}
      <div className="px-3 py-3 border-t border-gray-200 bg-bms-gray-lightest">
        <form
          onSubmit={(e) => { e.preventDefault(); handleSend() }}
          className="flex items-center gap-2"
        >
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="Ask about your data..."
            className="flex-1 px-3 py-2 text-sm rounded-lg border border-gray-200 bg-white text-bms-gray-darkest placeholder:text-bms-gray focus:outline-none focus:border-bms-purple focus:ring-1 focus:ring-bms-purple/30"
            disabled={loading}
          />
          <button
            type="submit"
            disabled={loading || !input.trim()}
            className="p-2 rounded-lg text-white disabled:opacity-40 cursor-pointer hover:scale-105 active:scale-95 transition-all"
            style={{ background: '#BE2BBB' }}
          >
            <Send className="w-4 h-4" />
          </button>
        </form>
      </div>
    </div>
  )
}
