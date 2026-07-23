'use client'

import React from 'react'
import { DollarSign, TrendingUp, AlertCircle, Award } from 'lucide-react'

interface MetricsSummary {
  total_revenue: number
  closed_won_revenue: number
  pipeline_value: number
  total_deals_count: number
  win_rate_percentage: number
  avg_deal_size: number
  total_work_orders_count: number
  delayed_work_orders_count: number
  avg_completion_days: number
}

interface MetricCardsProps {
  metrics?: MetricsSummary
}

export default function MetricCards({ metrics }: MetricCardsProps) {
  if (!metrics) return null

  const cards = [
    {
      title: 'Closed Won Revenue',
      value: `$${(metrics.closed_won_revenue ?? 0).toLocaleString('en-US', { minimumFractionDigits: 0, maximumFractionDigits: 0 })}`,
      subtitle: `Avg Deal: $${(metrics.avg_deal_size ?? 0).toLocaleString()}`,
      icon: DollarSign,
      color: 'from-emerald-500/20 to-teal-500/10 text-emerald-400 border-emerald-500/30'
    },
    {
      title: 'Active Pipeline Value',
      value: `$${(metrics.pipeline_value ?? 0).toLocaleString('en-US', { minimumFractionDigits: 0, maximumFractionDigits: 0 })}`,
      subtitle: `${metrics.total_deals_count ?? 0} active deals`,
      icon: TrendingUp,
      color: 'from-blue-500/20 to-indigo-500/10 text-blue-400 border-blue-500/30'
    },
    {
      title: 'Sales Win Rate',
      value: `${metrics.win_rate_percentage ?? 0}%`,
      subtitle: 'Conversion velocity',
      icon: Award,
      color: 'from-indigo-500/20 to-purple-500/10 text-indigo-400 border-indigo-500/30'
    },
    {
      title: 'Delayed Work Orders',
      value: `${metrics.delayed_work_orders_count ?? 0}`,
      subtitle: `Out of ${metrics.total_work_orders_count ?? 0} total projects`,
      icon: AlertCircle,
      color: metrics.delayed_work_orders_count > 0 
        ? 'from-rose-500/20 to-amber-500/10 text-rose-400 border-rose-500/30' 
        : 'from-emerald-500/20 to-teal-500/10 text-emerald-400 border-emerald-500/30'
    }
  ]

  return (
    <div className="grid grid-cols-2 lg:grid-cols-4 gap-3 mb-6">
      {cards.map((card, idx) => {
        const Icon = card.icon
        return (
          <div
            key={idx}
            className={`glass-card p-4 rounded-xl border bg-gradient-to-br ${card.color} transition-all hover:scale-[1.02]`}
          >
            <div className="flex items-center justify-between">
              <span className="text-xs font-medium text-gray-400">{card.title}</span>
              <Icon className="w-4 h-4 opacity-80" />
            </div>
            <div className="mt-2 text-xl font-bold text-gray-100 tracking-tight">{card.value}</div>
            <div className="mt-1 text-[11px] text-gray-400">{card.subtitle}</div>
          </div>
        )
      })}
    </div>
  )
}
