'use client'

import React, { useState, useRef, useEffect } from 'react'
import { Send, Bot, Sparkles, RefreshCw, AlertTriangle } from 'lucide-react'
import ChatMessage, { Message } from './ChatMessage'
import SuggestedQuestions from './SuggestedQuestions'

interface ChatInterfaceProps {
  onMetricsUpdate?: (metrics: any) => void
  onDataQualityUpdate?: (dq: any) => void
  onMockStatusUpdate?: (isMock: boolean) => void
  backendUrl: string
}

export default function ChatInterface({
  onMetricsUpdate,
  onDataQualityUpdate,
  onMockStatusUpdate,
  backendUrl
}: ChatInterfaceProps) {
  const [messages, setMessages] = useState<Message[]>([
    {
      id: 'init-1',
      role: 'assistant',
      content: 'Welcome to your **Monday.com AI Business Intelligence Agent**. I am connected to your **Deals** and **Work Orders** boards. Ask me any founder-level business questions regarding revenue, pipeline health, work order delays, or sector trends.',
      timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
    }
  ])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const messagesEndRef = useRef<HTMLDivElement>(null)

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }

  useEffect(() => {
    scrollToBottom()
  }, [messages, loading])

  // Core API Query Handler
  const handleSendQuery = async (queryText: string, selectedOptionId?: string) => {
    if (!queryText.trim() || loading) return

    const userMessageText = selectedOptionId ? `${queryText}` : queryText

    const userMsg: Message = {
      id: `user-${Date.now()}`,
      role: 'user',
      content: userMessageText,
      timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
    }

    setMessages((prev) => [...prev, userMsg])
    setInput('')
    setLoading(true)

    try {
      const res = await fetch(`${backendUrl}/api/chat`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          message: queryText,
          selected_option: selectedOptionId
        })
      })

      if (!res.ok) {
        throw new Error(`Server returned status ${res.status}`)
      }

      const data = await res.json()

      const botMsg: Message = {
        id: `bot-${Date.now()}`,
        role: 'assistant',
        content: data.answer,
        isAmbiguous: data.is_ambiguous,
        clarificationPrompt: data.clarification_prompt,
        clarifications: data.clarifications,
        timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
      }

      setMessages((prev) => [...prev, botMsg])

      // Propagate analytics and health updates up to parent dashboard
      if (data.metrics_summary && onMetricsUpdate) {
        onMetricsUpdate(data.metrics_summary)
      }
      if (data.data_quality && onDataQualityUpdate) {
        onDataQualityUpdate(data.data_quality)
      }
      if (data.raw_data_summary && onMockStatusUpdate) {
        onMockStatusUpdate(data.raw_data_summary.is_mock)
      }

    } catch (err: any) {
      console.error("Chat error:", err)
      const errorMsg: Message = {
        id: `err-${Date.now()}`,
        role: 'assistant',
        content: `⚠️ **Connection Error**: Unable to reach backend server at \`${backendUrl}\`. Please ensure the FastAPI backend is running.`,
        timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
      }
      setMessages((prev) => [...prev, errorMsg])
    } finally {
      setLoading(false)
    }
  }

  const handleOptionSelect = (optionId: string, label: string) => {
    const lastUserMsg = messages.filter((m) => m.role === 'user').pop()
    const query = lastUserMsg ? lastUserMsg.content : "Show revenue"
    handleSendQuery(query, optionId)
  }

  return (
    <div className="flex-1 flex flex-col h-full overflow-hidden glass-panel rounded-2xl border border-gray-800">
      {/* Messages Scroll View */}
      <div className="flex-1 overflow-y-auto p-4 sm:p-6 space-y-4">
        {messages.map((msg) => (
          <ChatMessage key={msg.id} message={msg} onOptionSelect={handleOptionSelect} />
        ))}

        {/* Typing Indicator */}
        {loading && (
          <div className="flex gap-3 my-4 items-center">
            <div className="w-8 h-8 rounded-xl bg-gradient-to-tr from-indigo-600 to-violet-500 flex items-center justify-center text-white shrink-0 animate-pulse">
              <Bot className="w-4 h-4" />
            </div>
            <div className="glass-panel p-3.5 rounded-2xl border border-gray-800 flex items-center gap-2 text-xs text-indigo-300">
              <Sparkles className="w-4 h-4 animate-spin text-indigo-400" />
              <span>Parsing query & analyzing Monday.com boards...</span>
            </div>
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* Suggested Starter Questions */}
      <div className="px-4 sm:px-6 border-t border-gray-800/60 bg-gray-900/40">
        <SuggestedQuestions onSelect={(q) => handleSendQuery(q)} />
      </div>

      {/* Input Form */}
      <div className="p-4 bg-gray-900/80 border-t border-gray-800">
        <form
          onSubmit={(e) => {
            e.preventDefault()
            handleSendQuery(input)
          }}
          className="flex gap-2"
        >
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="Ask anything (e.g., 'How is our pipeline?', 'Revenue by sector', 'How many work orders are delayed?')..."
            className="flex-1 bg-gray-800/90 border border-gray-700 rounded-xl px-4 py-3 text-xs sm:text-sm text-gray-100 placeholder-gray-400 focus:outline-none focus:border-indigo-500 transition-colors"
          />
          <button
            type="submit"
            disabled={!input.trim() || loading}
            className="bg-indigo-600 hover:bg-indigo-500 disabled:opacity-50 text-white p-3 rounded-xl transition-all shadow-md shadow-indigo-600/30 flex items-center justify-center"
          >
            <Send className="w-4 h-4" />
          </button>
        </form>
      </div>
    </div>
  )
}
