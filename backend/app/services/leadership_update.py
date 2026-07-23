from datetime import datetime
import pandas as pd
from app.services.monday_client import monday_client
from app.services.data_cleaner import data_cleaner
from app.services.query_engine import query_engine
from app.models.schemas import LeadershipBriefing

class LeadershipUpdateGenerator:
    async def generate_weekly_briefing(self) -> LeadershipBriefing:
        """Generates a structured executive briefing from current Monday.com board data."""

        deals_raw, work_orders_raw, is_mock = await monday_client.get_all_boards()

        # Use unified clean_all API
        df_deals, df_work_orders = data_cleaner.clean_all(deals_raw, work_orders_raw)

        metrics  = query_engine.calculate_metrics_summary(df_deals, df_work_orders)
        pipeline = query_engine.get_pipeline_health(df_deals)
        sectors  = query_engine.get_revenue_by_sector(df_deals, df_work_orders)
        top_deals = query_engine.get_top_deals(df_deals, top_n=5)
        fin_summary = query_engine.get_work_order_financial_summary(df_work_orders)
        funnel_bd   = query_engine.get_deal_funnel_breakdown(df_deals)

        # Build delayed WO list using real CSV field names
        delayed_wo = query_engine.get_delayed_work_orders(df_work_orders)
        delayed_list = []
        if not delayed_wo.empty:
            for _, row in delayed_wo.head(10).iterrows():
                delayed_list.append({
                    "deal_name": row.get("deal_name", "N/A"),
                    "customer_code": row.get("customer_code", "N/A"),
                    "sector": row.get("sector", "N/A"),
                    "execution_status": row.get("execution_status", "N/A"),
                    "probable_end_date": row.get("probable_end_date", ""),
                    "amount_excl_gst": float(row.get("billed_excl_gst", 0))
                })

        today_str = datetime.now().strftime("%B %d, %Y")

        # Top 2 sectors by revenue
        top2_share = sum(s.get("revenue_share_pct", 0) for s in sectors[:2]) if sectors else 0

        exec_summary = (
            f"Weekly executive update – {today_str}. "
            f"Business has invoiced **₹{metrics.closed_won_revenue:,.0f}** (Excl. GST) from Won deals. "
            f"Active pipeline stands at **₹{metrics.pipeline_value:,.0f}**. "
            f"Deal win rate is **{metrics.win_rate_percentage}%**. "
            f"Work orders total **{metrics.total_work_orders_count}**, of which **{metrics.delayed_work_orders_count}** are delayed or stuck. "
            f"Total accounts receivable: **₹{fin_summary.get('total_accounts_receivable', 0):,.0f}**."
        )

        risks = [
            f"Sector Concentration: Top 2 sectors contribute {top2_share:.0f}% of billed revenue — monitor diversification.",
            f"Execution Delays: {metrics.delayed_work_orders_count} work order(s) stuck/overdue — risk to client satisfaction.",
            f"Accounts Receivable: ₹{fin_summary.get('total_accounts_receivable', 0):,.0f} outstanding — initiate collection follow-up.",
            f"Pipeline Coverage: {len(df_deals[df_deals.get('funnel_category', pd.Series()) == 'Pipeline']) if not df_deals.empty else 0} active pipeline deals — assess conversion velocity.",
        ]

        recommendations = [
            "Unblock Pause/Struck work orders; assign dedicated project manager for stuck items.",
            "Prioritise AR collection for accounts with 60+ day outstanding invoices.",
            "Push high-probability ('High' closure) pipeline deals to closure this quarter.",
            "Ensure all deals have accurate tentative close dates for reliable revenue forecasting.",
            "Mandate monthly Execution Status updates in Work Orders board for real-time ops visibility.",
        ]

        billing_rate = fin_summary.get("billing_rate_pct", 0)
        collection_rate = fin_summary.get("collection_rate_pct", 0)

        dq_disclaimer = (
            f"Data fetched from Monday.com boards ({'Mock Mode — using CSV-derived sample data' if is_mock else 'Live GraphQL API'}). "
            f"Billing Rate: {billing_rate}% | Collection Rate: {collection_rate}%. "
            f"Currency: Indian Rupees (INR), Excl. GST unless stated."
        )

        return LeadershipBriefing(
            generated_at=today_str,
            executive_summary=exec_summary,
            revenue_metrics={
                "closed_won_revenue_excl_gst": metrics.closed_won_revenue,
                "avg_deal_size": metrics.avg_deal_size,
                "win_rate_percentage": metrics.win_rate_percentage,
                "total_billed_excl_gst": fin_summary.get("total_billed_excl_gst", 0),
                "total_collected_incl_gst": fin_summary.get("total_collected_incl_gst", 0),
                "accounts_receivable": fin_summary.get("total_accounts_receivable", 0),
                "billing_rate_pct": billing_rate,
                "collection_rate_pct": collection_rate,
            },
            pipeline_health={
                "total_pipeline_value": metrics.pipeline_value,
                "open_deals_count": pipeline.get("open_deals_count", 0),
                "weighted_pipeline_value": pipeline.get("weighted_pipeline", 0.0),
                "won_deals_count": pipeline.get("won_deals_count", 0),
                "funnel_breakdown": funnel_bd.get("by_funnel_category", {}),
            },
            top_deals=top_deals,
            delayed_work_orders=delayed_list,
            sector_performance=sectors,
            key_risks=risks,
            strategic_recommendations=recommendations,
            data_quality_disclaimer=dq_disclaimer
        )

leadership_update_generator = LeadershipUpdateGenerator()
