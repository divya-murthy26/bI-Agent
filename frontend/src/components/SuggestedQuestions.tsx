'use client'

import React from 'react'
import { Sparkles } from 'lucide-react'

interface SuggestedQuestionsProps {
  onSelect: (question: string) => void
}

const SUGGESTIONS = [
  "How is our pipeline?",
  "Revenue this quarter?",
  "Deals closing this month?",
  "Average project completion time?",
  "Energy sector performance",
  "How many work orders are delayed?",
  "Top customers",
  "Which deals have highest probability?",
  "Revenue by sector",
  "Compare sales and execution.",
  "Show revenue" // Ambiguous question test!
]

export default function SuggestedQuestions({ onSelect }: SuggestedQuestionsProps) {
  return (
    <div className="my-4">
      <div className="flex items-center gap-1.5 text-xs text-indigo-400 font-medium mb-2.5">
        <Sparkles className="w-3.5 h-3.5" />
        <span>Executive Intelligence Starter Queries</span>
      </div>
      <div className="flex flex-wrap gap-2">
        {SUGGESTIONS.map((q, idx) => (
          <button
            key={idx}
            onClick={() => onSelect(q)}
            className="text-xs bg-gray-800/80 hover:bg-indigo-600/30 hover:text-indigo-200 text-gray-300 px-3 py-1.5 rounded-full border border-gray-700/70 hover:border-indigo-500/40 transition-all text-left"
          >
            {q}
          </button>
        ))}
      </div>
    </div>
  )
}
