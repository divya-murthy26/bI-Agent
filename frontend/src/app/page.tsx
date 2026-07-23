'use client'

import React, { useState, useEffect } from 'react'
import Sidebar from '@/components/Sidebar'
import DataQualityBanner from '@/components/DataQualityBanner'
import MetricCards from '@/components/MetricCards'
import ChatInterface from '@/components/ChatInterface'
import LeadershipUpdateModal from '@/components/LeadershipUpdateModal'
import ConfigModal from '@/components/ConfigModal'
import { LayoutDashboard, FileText, Menu, RefreshCw } from 'lucide-react'

const BACKEND_URL = process.env.NEXT_PUBLIC_BACKEND_URL || 'http://localhost:8000'

export default function Home() {
  const [metrics, setMetrics] = useState<any>({
    total_revenue: 1780000,
    closed_won_revenue: 1780000,
    pipeline_value: 4450000,
    total_deals_count: 11,
    win_rate_percentage: 83.3,
    avg_deal_size: 618181.82,
    total_work_orders_count: 8,
    delayed_work_orders_count: 3,
    avg_completion_days: 57.5
  })
  const [dataQuality, setDataQuality] = useState<any>({
    total_deals: 11,
    total_work_orders: 8,
    missing_close_dates: 2,
    null_project_names: 1,
    duplicate_records: 1,
    warnings: [
      '2 deal(s) are missing expected close dates.',
      '1 work order(s) have null or empty project names.',
      '1 duplicate record(s) detected and deduplicated.'
    ],
    data_health_score: 87.5
  })
  const [isMock, setIsMock] = useState<boolean>(true)
  const [isLeadershipOpen, setIsLeadershipOpen] = useState<boolean>(false)
  const [leadershipBriefing, setLeadershipBriefing] = useState<any>(null)
  const [isBriefingLoading, setIsBriefingLoading] = useState<boolean>(false)
  const [isConfigOpen, setIsConfigOpen] = useState<boolean>(false)

  // Fetch initial board status on mount
  const fetchInitialStatus = async () => {
    try {
      const res = await fetch(`${BACKEND_URL}/api/boards/status`)
      if (res.ok) {
        const data = await res.json()
        setIsMock(data.is_mock)
      }
    } catch (e) {
      console.log("Status fetch info:", e)
    }
  }

  useEffect(() => {
    fetchInitialStatus()
  }, [])

  // Handle Leadership Briefing Modal Open
  const handleOpenLeadershipBriefing = async () => {
    setIsLeadershipOpen(true)
    setIsBriefingLoading(true)
    try {
      const res = await fetch(`${BACKEND_URL}/api/leadership-update`)
      if (res.ok) {
        const data = await res.json()
        setLeadershipBriefing(data)
      }
    } catch (e) {
      console.error("Failed to fetch briefing:", e)
    } finally {
      setIsBriefingLoading(false)
    }
  }

  // Handle Flush Board Cache
  const handleClearCache = async () => {
    try {
      await fetch(`${BACKEND_URL}/api/cache/clear`, { method: 'POST' })
      await fetchInitialStatus()
    } catch (e) {
      console.error("Clear cache failed:", e)
    }
  }

  return (
    <div className="flex h-screen overflow-hidden bg-[#0b0f19] text-gray-100">
      {/* Sidebar */}
      <Sidebar
        onNewChat={() => window.location.reload()}
        onOpenLeadershipBriefing={handleOpenLeadershipBriefing}
        onOpenConfig={() => setIsConfigOpen(true)}
        onClearCache={handleClearCache}
        isMock={isMock}
      />

      {/* Main Content Area */}
      <main className="flex-1 flex flex-col h-full overflow-hidden p-3 sm:p-6 space-y-4">
        {/* Top Header Navigation */}
        <header className="flex items-center justify-between glass-panel p-4 rounded-2xl border border-gray-800">
          <div className="flex items-center gap-3">
            <div className="w-8 h-8 rounded-lg bg-indigo-600/20 border border-indigo-500/30 flex items-center justify-center text-indigo-400 md:hidden">
              <LayoutDashboard className="w-4 h-4" />
            </div>
            <div>
              <h1 className="text-base font-bold text-gray-100 tracking-tight">Executive Business Intelligence Center</h1>
              <p className="text-xs text-gray-400">Live Monday.com Deals & Work Orders Analytics Engine</p>
            </div>
          </div>

          <div className="flex items-center gap-2">
            <button
              onClick={handleOpenLeadershipBriefing}
              className="flex items-center gap-1.5 bg-indigo-600/20 hover:bg-indigo-600/30 text-indigo-300 border border-indigo-500/30 px-3.5 py-1.5 rounded-xl text-xs font-semibold transition-all"
            >
              <FileText className="w-4 h-4 text-indigo-400" />
              <span className="hidden sm:inline">Weekly Executive Briefing</span>
            </button>
          </div>
        </header>

        {/* Data Quality & Health Banner */}
        <DataQualityBanner
          dataQuality={dataQuality}
          isMock={isMock}
          onRefresh={handleClearCache}
        />

        {/* Metric Cards */}
        <MetricCards metrics={metrics} />

        {/* Chat Interface */}
        <ChatInterface
          onMetricsUpdate={(m) => setMetrics(m)}
          onDataQualityUpdate={(dq) => setDataQuality(dq)}
          onMockStatusUpdate={(mock) => setIsMock(mock)}
          backendUrl={BACKEND_URL}
        />
      </main>

      {/* Modals */}
      <LeadershipUpdateModal
        isOpen={isLeadershipOpen}
        onClose={() => setIsLeadershipOpen(false)}
        briefing={leadershipBriefing}
        isLoading={isBriefingLoading}
      />

      <ConfigModal
        isOpen={isConfigOpen}
        onClose={() => setIsConfigOpen(false)}
      />
    </div>
  )
}
