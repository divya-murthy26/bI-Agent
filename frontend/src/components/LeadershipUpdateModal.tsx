'use client'

import React from 'react'
import { X, FileText, Download, ShieldAlert, Sparkles, TrendingUp, AlertTriangle } from 'lucide-react'

interface LeadershipBriefingData {
  generated_at: string
  executive_summary: string
  revenue_metrics: {
    closed_won_revenue: number
    avg_deal_size: number
    win_rate_percentage: number
  }
  pipeline_health: {
    total_pipeline_value: number
    open_deals_count: number
    weighted_pipeline_value: number
  }
  top_deals: Array<{
    deal_name: string
    customer: string
    sector: string
    deal_value: number
    stage: string
  }>
  delayed_work_orders: Array<{
    project_name: string
    customer: string
    sector: string
    due_date: string
    contract_value: number
  }>
  sector_performance: Array<{
    sector: string
    revenue: number
    percentage_share: number
  }>
  key_risks: string[]
  strategic_recommendations: string[]
  data_quality_disclaimer: string
}

interface LeadershipUpdateModalProps {
  isOpen: boolean
  onClose: () => void
  briefing: LeadershipBriefingData | null
  isLoading: boolean
}

export default function LeadershipUpdateModal({ isOpen, onClose, briefing, isLoading }: LeadershipUpdateModalProps) {
  if (!isOpen) return null

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/70 backdrop-blur-sm">
      <div className="bg-[#111827] border border-gray-800 rounded-2xl w-full max-w-4xl max-h-[90vh] flex flex-col shadow-2xl overflow-hidden">
        {/* Header */}
        <div className="px-6 py-4 border-b border-gray-800 flex items-center justify-between bg-gradient-to-r from-indigo-900/30 via-gray-900 to-gray-900">
          <div className="flex items-center gap-3">
            <div className="p-2 bg-indigo-600/20 border border-indigo-500/30 rounded-xl text-indigo-400">
              <FileText className="w-5 h-5" />
            </div>
            <div>
              <h2 className="text-base font-bold text-gray-100">Weekly Executive Leadership Briefing</h2>
              <p className="text-xs text-gray-400">Generated from live Monday.com board analytics</p>
            </div>
          </div>
          <button
            onClick={onClose}
            className="text-gray-400 hover:text-gray-200 p-2 rounded-lg hover:bg-gray-800 transition-colors"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Content */}
        <div className="p-6 overflow-y-auto space-y-6">
          {isLoading ? (
            <div className="py-20 text-center space-y-3">
              <Sparkles className="w-8 h-8 text-indigo-400 animate-spin mx-auto" />
              <p className="text-sm font-medium text-gray-300">Synthesizing executive briefing from Deals & Work Orders boards...</p>
            </div>
          ) : briefing ? (
            <>
              {/* Executive Summary */}
              <div className="glass-card p-4 rounded-xl border border-indigo-500/30 bg-indigo-500/5">
                <div className="flex items-center gap-2 text-xs font-semibold text-indigo-400 mb-1.5">
                  <Sparkles className="w-4 h-4" />
                  <span>Executive Overview • {briefing.generated_at}</span>
                </div>
                <p className="text-xs text-gray-200 leading-relaxed font-medium">
                  {briefing.executive_summary}
                </p>
              </div>

              {/* Metrics Grid */}
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div className="p-4 rounded-xl bg-gray-900/80 border border-gray-800">
                  <h4 className="text-xs font-bold text-gray-400 uppercase tracking-wider mb-3">Revenue & Win Rate</h4>
                  <div className="space-y-2">
                    <div className="flex justify-between text-xs">
                      <span className="text-gray-400">Closed Won Revenue:</span>
                      <span className="font-bold text-emerald-400">${(briefing.revenue_metrics.closed_won_revenue ?? 0).toLocaleString()}</span>
                    </div>
                    <div className="flex justify-between text-xs">
                      <span className="text-gray-400">Average Deal Size:</span>
                      <span className="font-semibold text-gray-200">${(briefing.revenue_metrics.avg_deal_size ?? 0).toLocaleString()}</span>
                    </div>
                    <div className="flex justify-between text-xs">
                      <span className="text-gray-400">Win Rate:</span>
                      <span className="font-semibold text-indigo-400">{briefing.revenue_metrics.win_rate_percentage}%</span>
                    </div>
                  </div>
                </div>

                <div className="p-4 rounded-xl bg-gray-900/80 border border-gray-800">
                  <h4 className="text-xs font-bold text-gray-400 uppercase tracking-wider mb-3">Pipeline Health</h4>
                  <div className="space-y-2">
                    <div className="flex justify-between text-xs">
                      <span className="text-gray-400">Active Pipeline Value:</span>
                      <span className="font-bold text-blue-400">${(briefing.pipeline_health.total_pipeline_value ?? 0).toLocaleString()}</span>
                    </div>
                    <div className="flex justify-between text-xs">
                      <span className="text-gray-400">Weighted Pipeline:</span>
                      <span className="font-semibold text-gray-200">${(briefing.pipeline_health.weighted_pipeline_value ?? 0).toLocaleString()}</span>
                    </div>
                    <div className="flex justify-between text-xs">
                      <span className="text-gray-400">Open Opportunities:</span>
                      <span className="font-semibold text-gray-200">{briefing.pipeline_health.open_deals_count} deals</span>
                    </div>
                  </div>
                </div>
              </div>

              {/* Sector Performance */}
              <div>
                <h4 className="text-xs font-bold text-gray-300 uppercase tracking-wider mb-2.5">Sector Revenue Contribution</h4>
                <div className="space-y-2">
                  {briefing.sector_performance.map((sec, i) => (
                    <div key={i} className="flex items-center justify-between text-xs p-2.5 rounded-lg bg-gray-900 border border-gray-800">
                      <span className="font-medium text-gray-200">{sec.sector}</span>
                      <div className="flex items-center gap-3">
                        <div className="w-24 bg-gray-800 h-2 rounded-full overflow-hidden hidden sm:block">
                          <div className="bg-indigo-500 h-full rounded-full" style={{ width: `${sec.percentage_share}%` }} />
                        </div>
                        <span className="font-semibold text-gray-300">${sec.revenue.toLocaleString()}</span>
                        <span className="text-indigo-400 font-bold w-10 text-right">{sec.percentage_share}%</span>
                      </div>
                    </div>
                  ))}
                </div>
              </div>

              {/* Delayed Work Orders */}
              {briefing.delayed_work_orders.length > 0 && (
                <div>
                  <div className="flex items-center gap-2 text-xs font-bold text-rose-400 uppercase tracking-wider mb-2.5">
                    <AlertTriangle className="w-4 h-4" />
                    <span>Delayed Execution Work Orders ({briefing.delayed_work_orders.length})</span>
                  </div>
                  <div className="space-y-2">
                    {briefing.delayed_work_orders.map((wo, idx) => (
                      <div key={idx} className="p-3 rounded-xl bg-rose-500/5 border border-rose-500/20 text-xs flex justify-between items-center">
                        <div>
                          <div className="font-semibold text-gray-200">{wo.project_name}</div>
                          <div className="text-gray-400 text-[11px] mt-0.5">{wo.customer} • {wo.sector}</div>
                        </div>
                        <div className="text-right">
                          <span className="px-2 py-0.5 rounded bg-rose-500/20 text-rose-300 text-[10px] font-bold">{wo.status}</span>
                          <div className="text-gray-400 text-[11px] mt-1">Due: {wo.due_date}</div>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* Risks & Strategic Recommendations */}
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div className="p-4 rounded-xl bg-amber-500/5 border border-amber-500/20">
                  <h4 className="text-xs font-bold text-amber-300 uppercase tracking-wider mb-2">Key Executive Risks</h4>
                  <ul className="space-y-1.5 text-xs text-gray-300 list-disc pl-4">
                    {briefing.key_risks.map((risk, i) => (
                      <li key={i}>{risk}</li>
                    ))}
                  </ul>
                </div>

                <div className="p-4 rounded-xl bg-emerald-500/5 border border-emerald-500/20">
                  <h4 className="text-xs font-bold text-emerald-300 uppercase tracking-wider mb-2">Strategic Action Plan</h4>
                  <ul className="space-y-1.5 text-xs text-gray-300 list-disc pl-4">
                    {briefing.strategic_recommendations.map((rec, i) => (
                      <li key={i}>{rec}</li>
                    ))}
                  </ul>
                </div>
              </div>

              {/* Disclaimer */}
              <div className="text-[11px] text-gray-400 border-t border-gray-800 pt-3 italic">
                {briefing.data_quality_disclaimer}
              </div>
            </>
          ) : (
            <p className="text-xs text-gray-400 text-center py-10">No briefing data available.</p>
          )}
        </div>

        {/* Footer */}
        <div className="px-6 py-3 border-t border-gray-800 bg-gray-900/50 flex justify-between items-center">
          <span className="text-xs text-gray-400">Executive Briefing Format • Confidential</span>
          <button
            onClick={onClose}
            className="px-4 py-1.5 rounded-lg bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-semibold transition-colors"
          >
            Close Briefing
          </button>
        </div>
      </div>
    </div>
  )
}
