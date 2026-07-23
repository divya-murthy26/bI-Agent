'use client'

import React from 'react'
import { X, Key, Database, Sparkles, CheckCircle2 } from 'lucide-react'

interface ConfigModalProps {
  isOpen: boolean
  onClose: () => void
}

export default function ConfigModal({ isOpen, onClose }: ConfigModalProps) {
  if (!isOpen) return null

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/70 backdrop-blur-sm">
      <div className="bg-[#111827] border border-gray-800 rounded-2xl w-full max-w-md p-6 shadow-2xl space-y-5">
        <div className="flex items-center justify-between border-b border-gray-800 pb-3">
          <div className="flex items-center gap-2">
            <Key className="w-5 h-5 text-indigo-400" />
            <h3 className="font-bold text-sm text-gray-100">API & Integration Settings</h3>
          </div>
          <button onClick={onClose} className="text-gray-400 hover:text-gray-200 p-1">
            <X className="w-5 h-5" />
          </button>
        </div>

        <div className="space-y-4 text-xs">
          <div>
            <label className="block text-gray-400 font-semibold mb-1">Monday.com API v2 Token</label>
            <input
              type="password"
              placeholder="e.g. eyJhbGciOiJIUzI1NiJ9..."
              disabled
              value="********************"
              className="w-full bg-gray-900 border border-gray-800 rounded-lg p-2.5 text-gray-400 cursor-not-allowed"
            />
            <p className="text-[10px] text-gray-400 mt-1">Configured via backend .env file (`MONDAY_API_TOKEN`)</p>
          </div>

          <div>
            <label className="block text-gray-400 font-semibold mb-1">Deals Board ID</label>
            <input
              type="text"
              placeholder="e.g. 123456789"
              disabled
              value="deals_mock_board"
              className="w-full bg-gray-900 border border-gray-800 rounded-lg p-2.5 text-gray-400 cursor-not-allowed"
            />
          </div>

          <div>
            <label className="block text-gray-400 font-semibold mb-1">Work Orders Board ID</label>
            <input
              type="text"
              placeholder="e.g. 987654321"
              disabled
              value="work_orders_mock_board"
              className="w-full bg-gray-900 border border-gray-800 rounded-lg p-2.5 text-gray-400 cursor-not-allowed"
            />
          </div>

          <div className="p-3 bg-emerald-500/10 border border-emerald-500/20 rounded-xl flex items-center gap-2 text-emerald-300">
            <CheckCircle2 className="w-4 h-4 shrink-0 text-emerald-400" />
            <span>Out-of-the-box fallback generator active. System runs seamlessly with or without live API keys!</span>
          </div>
        </div>

        <div className="pt-2 flex justify-end">
          <button
            onClick={onClose}
            className="px-4 py-2 bg-indigo-600 hover:bg-indigo-500 text-white rounded-lg text-xs font-semibold"
          >
            Close Settings
          </button>
        </div>
      </div>
    </div>
  )
}
