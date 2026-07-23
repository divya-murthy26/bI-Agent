'use client'

import React from 'react'
import { LayoutDashboard, FileText, Settings, RefreshCw, MessageSquare, Plus, CheckCircle2, AlertCircle } from 'lucide-react'

interface SidebarProps {
  onNewChat: () => void
  onOpenLeadershipBriefing: () => void
  onOpenConfig: () => void
  onClearCache: () => void
  isMock: boolean
}

export default function Sidebar({
  onNewChat,
  onOpenLeadershipBriefing,
  onOpenConfig,
  onClearCache,
  isMock
}: SidebarProps) {
  return (
    <aside className="w-72 bg-[#0d1322] border-r border-gray-800/80 flex flex-col justify-between p-4 hidden md:flex shrink-0 h-screen sticky top-0">
      <div className="space-y-6">
        {/* App Title */}
        <div className="flex items-center gap-3 px-2">
          <div className="w-9 h-9 rounded-xl bg-gradient-to-tr from-indigo-600 to-violet-500 flex items-center justify-center text-white shadow-lg shadow-indigo-500/25">
            <LayoutDashboard className="w-5 h-5" />
          </div>
          <div>
            <h1 className="font-bold text-sm text-gray-100 tracking-tight">Antigravity BI Agent</h1>
            <p className="text-[11px] text-gray-400">Monday.com Analytics</p>
          </div>
        </div>

        {/* New Chat Button */}
        <button
          onClick={onNewChat}
          className="w-full flex items-center justify-center gap-2 bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-semibold py-2.5 px-4 rounded-xl transition-all shadow-md shadow-indigo-600/20"
        >
          <Plus className="w-4 h-4" />
          <span>New Conversation</span>
        </button>

        {/* Navigation Section */}
        <div className="space-y-1">
          <div className="text-[11px] font-bold text-gray-500 uppercase tracking-wider px-2 mb-2">
            Executive Tools
          </div>
          <button
            onClick={onOpenLeadershipBriefing}
            className="w-full flex items-center gap-3 text-xs text-gray-300 hover:text-white hover:bg-gray-800/60 py-2.5 px-3 rounded-xl transition-all font-medium text-left group"
          >
            <FileText className="w-4 h-4 text-indigo-400 group-hover:scale-110 transition-transform" />
            <span>Weekly Leadership Briefing</span>
          </button>
          <button
            onClick={onClearCache}
            className="w-full flex items-center gap-3 text-xs text-gray-300 hover:text-white hover:bg-gray-800/60 py-2.5 px-3 rounded-xl transition-all font-medium text-left group"
          >
            <RefreshCw className="w-4 h-4 text-emerald-400 group-hover:rotate-180 transition-transform duration-500" />
            <span>Flush Board Cache</span>
          </button>
          <button
            onClick={onOpenConfig}
            className="w-full flex items-center gap-3 text-xs text-gray-300 hover:text-white hover:bg-gray-800/60 py-2.5 px-3 rounded-xl transition-all font-medium text-left group"
          >
            <Settings className="w-4 h-4 text-purple-400 group-hover:rotate-90 transition-transform duration-300" />
            <span>API & Board Settings</span>
          </button>
        </div>

        {/* Recent Topics */}
        <div className="space-y-2">
          <div className="text-[11px] font-bold text-gray-500 uppercase tracking-wider px-2">
            Suggested Analysis
          </div>
          <div className="space-y-1 text-xs text-gray-400 px-2">
            <div className="flex items-center gap-2 py-1 hover:text-gray-200 cursor-pointer">
              <MessageSquare className="w-3.5 h-3.5 text-gray-500" />
              <span>Pipeline & Win Rate</span>
            </div>
            <div className="flex items-center gap-2 py-1 hover:text-gray-200 cursor-pointer">
              <MessageSquare className="w-3.5 h-3.5 text-gray-500" />
              <span>Manufacturing Delays</span>
            </div>
            <div className="flex items-center gap-2 py-1 hover:text-gray-200 cursor-pointer">
              <MessageSquare className="w-3.5 h-3.5 text-gray-500" />
              <span>Energy Sector Revenue</span>
            </div>
          </div>
        </div>
      </div>

      {/* Footer Status */}
      <div className="pt-4 border-t border-gray-800/80">
        <div className="p-3 rounded-xl bg-gray-900/90 border border-gray-800 text-xs">
          <div className="flex items-center gap-2 font-medium text-gray-300">
            {isMock ? (
              <AlertCircle className="w-4 h-4 text-amber-400" />
            ) : (
              <CheckCircle2 className="w-4 h-4 text-emerald-400" />
            )}
            <span>{isMock ? 'Demo Mode Active' : 'Live GraphQL Connected'}</span>
          </div>
          <p className="text-[11px] text-gray-400 mt-1">
            {isMock ? 'Using sample Deals & Work Orders boards.' : 'Connected to live monday.com API.'}
          </p>
        </div>
      </div>
    </aside>
  )
}
