'use client'

import React from 'react'
import { Bot, User, HelpCircle, AlertCircle, Copy, Check } from 'lucide-react'

export interface ClarificationOption {
  id: str
  label: string
  description: string
}

export interface Message {
  id: string
  role: 'user' | 'assistant'
  content: string
  isAmbiguous?: boolean
  clarificationPrompt?: string
  clarifications?: ClarificationOption[]
  timestamp: string
}

interface ChatMessageProps {
  message: Message
  onOptionSelect?: (optionId: string, label: string) => void
}

export default function ChatMessage({ message, onOptionSelect }: ChatMessageProps) {
  const [copied, setCopied] = React.useState(false)
  const isUser = message.role === 'user'

  const handleCopy = () => {
    navigator.clipboard.writeText(message.content)
    setCopied(true)
    setTimeout(() => setCopied(false), 2000)
  }

  // Format markdown-like elements (bold, blockquotes, bullets)
  const formatContent = (text: string) => {
    const lines = text.split('\n')
    return lines.map((line, i) => {
      let content: React.ReactNode = line

      // Blockquotes
      if (line.startsWith('>')) {
        return (
          <div key={i} className="my-2 p-2.5 bg-amber-500/10 border-l-4 border-amber-500 rounded-r-lg text-amber-200 text-xs font-medium">
            {line.replace(/^>\s?/, '')}
          </div>
        )
      }

      // Headers
      if (line.startsWith('### ')) {
        return <h3 key={i} className="text-sm font-bold text-indigo-300 mt-3 mb-1">{line.replace('### ', '')}</h3>
      }
      if (line.startsWith('## ')) {
        return <h2 key={i} className="text-base font-bold text-gray-100 mt-4 mb-2">{line.replace('## ', '')}</h2>
      }

      // Simple inline formatting for **bold**
      const parts = line.split(/(\*\*.*?\*\*)/g)
      const formattedParts = parts.map((part, pIdx) => {
        if (part.startsWith('**') && part.endsWith('**')) {
          return <strong key={pIdx} className="font-semibold text-indigo-200">{part.slice(2, -2)}</strong>
        }
        return part
      })

      // Bullets
      if (line.trim().startsWith('- ') || line.trim().startsWith('1. ') || line.trim().startsWith('2. ')) {
        return <li key={i} className="ml-4 list-disc text-xs text-gray-300 leading-relaxed my-0.5">{formattedParts}</li>
      }

      return <p key={i} className="text-xs text-gray-300 leading-relaxed my-1">{formattedParts}</p>
    })
  }

  return (
    <div className={`flex gap-3 my-4 ${isUser ? 'justify-end' : 'justify-start'}`}>
      {!isUser && (
        <div className="w-8 h-8 rounded-xl bg-gradient-to-tr from-indigo-600 to-violet-500 flex items-center justify-center text-white shrink-0 shadow-lg shadow-indigo-500/20">
          <Bot className="w-4 h-4" />
        </div>
      )}

      <div className={`max-w-2xl rounded-2xl p-4 ${
        isUser 
          ? 'bg-indigo-600 text-white rounded-tr-none' 
          : 'glass-panel border border-gray-800 text-gray-200 rounded-tl-none'
      }`}>
        <div className="flex items-center justify-between gap-4 mb-1">
          <span className="text-[10px] font-medium opacity-60">
            {isUser ? 'You' : 'Business Intelligence Agent'} • {message.timestamp}
          </span>
          {!isUser && (
            <button
              onClick={handleCopy}
              className="text-gray-400 hover:text-gray-200 text-[10px] flex items-center gap-1 transition-colors"
            >
              {copied ? <Check className="w-3 h-3 text-emerald-400" /> : <Copy className="w-3 h-3" />}
              {copied ? 'Copied' : 'Copy'}
            </button>
          )}
        </div>

        <div className="space-y-1">
          {formatContent(message.content)}
        </div>

        {/* Requirement 5: Ambiguity Clarification Options UI */}
        {message.isAmbiguous && message.clarifications && (
          <div className="mt-4 pt-3 border-t border-gray-700/60">
            <div className="flex items-center gap-2 text-xs font-semibold text-amber-300 mb-2">
              <HelpCircle className="w-4 h-4 text-amber-400" />
              <span>{message.clarificationPrompt || 'Please clarify your intent:'}</span>
            </div>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-2 mt-2">
              {message.clarifications.map((opt) => (
                <button
                  key={opt.id}
                  onClick={() => onOptionSelect && onOptionSelect(opt.id, opt.label)}
                  className="text-left p-3 rounded-xl bg-gray-800/90 hover:bg-indigo-600/30 border border-gray-700 hover:border-indigo-500/50 transition-all group"
                >
                  <div className="text-xs font-semibold text-gray-200 group-hover:text-indigo-200">{opt.label}</div>
                  <div className="text-[11px] text-gray-400 mt-0.5">{opt.description}</div>
                </button>
              ))}
            </div>
          </div>
        )}
      </div>

      {isUser && (
        <div className="w-8 h-8 rounded-xl bg-gray-700 flex items-center justify-center text-gray-300 shrink-0">
          <User className="w-4 h-4" />
        </div>
      )}
    </div>
  )
}
