'use client'

import React from 'react'
import { AlertTriangle, Database, CheckCircle2, RefreshCw } from 'lucide-react'

interface DataQualityBannerProps {
  dataQuality?: {
    total_deals: number
    total_work_orders: number
    missing_close_dates: number
    null_project_names: number
    duplicate_records: number
    warnings: string[]
    data_health_score: number
  }
  isMock: boolean
  onRefresh: () => void
}

export default function DataQualityBanner({ dataQuality, isMock, onRefresh }: DataQualityBannerProps) {
  if (!dataQuality) return null

  const healthScore = dataQuality.data_health_score ?? 100
  const isHealthy = healthScore >= 85

  return (
    <div className="w-full glass-panel rounded-xl p-4 mb-4 border border-gray-800">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div className="flex items-center gap-3">
          <div className={`p-2.5 rounded-lg ${isHealthy ? 'bg-emerald-500/10 text-emerald-400 border border-emerald-500/20' : 'bg-amber-500/10 text-amber-400 border border-amber-500/20'}`}>
            {isHealthy ? <CheckCircle2 className="w-5 h-5" /> : <AlertTriangle className="w-5 h-5" />}
          </div>
          <div>
            <div className="flex items-center gap-2">
              <h3 className="font-semibold text-sm text-gray-200">Monday.com Live Data Health</h3>
              <span className={`text-xs px-2 py-0.5 rounded-full font-medium ${isMock ? 'bg-indigo-500/20 text-indigo-300 border border-indigo-500/30' : 'bg-emerald-500/20 text-emerald-300 border border-emerald-500/30'}`}>
                {isMock ? 'Demo Mode (Mock Dataset)' : 'Live GraphQL Connected'}
              </span>
            </div>
            <p className="text-xs text-gray-400 mt-0.5">
              Parsed {dataQuality.total_deals} Deals & {dataQuality.total_work_orders} Work Orders. Data Completeness Score: <span className="font-bold text-gray-200">{healthScore}%</span>
            </p>
          </div>
        </div>

        <div className="flex items-center gap-3">
          {dataQuality.warnings.length > 0 && (
            <div className="text-xs text-amber-300/90 bg-amber-500/10 px-3 py-1.5 rounded-lg border border-amber-500/20 max-w-md hidden md:block">
              {dataQuality.warnings[0]} {dataQuality.warnings.length > 1 && `(+${dataQuality.warnings.length - 1} more)`}
            </div>
          )}
          <button
            onClick={onRefresh}
            className="flex items-center gap-1.5 text-xs bg-gray-800 hover:bg-gray-700 text-gray-300 px-3 py-1.5 rounded-lg transition-colors border border-gray-700 font-medium"
          >
            <RefreshCw className="w-3.5 h-3.5" />
            Refresh Board Data
          </button>
        </div>
      </div>
    </div>
  )
}
