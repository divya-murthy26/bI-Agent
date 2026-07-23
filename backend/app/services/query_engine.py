import pandas as pd
import numpy as np
from datetime import datetime
from typing import Dict, Any, List
from app.models.schemas import MetricsSummary

class QueryEngine:
    """
    Converts cleaned DataFrames (from DataCleaner) into BI metrics.
    Uses the real CSV field names:
      Deals:       deal_status, deal_stage, funnel_category, deal_value, sector, owner_code
      Work Orders: execution_status, amount_incl_gst, billed_incl_gst, collected_amount,
                   amount_receivable, amount_to_bill, sector, owner_code
    """

    # ── Deal stage groupings (from actual Deals board stage labels) ──────────
    WON_STAGES    = {"G. Project Won", "H. Work Order Received", "Project Completed"}
    LOST_STAGES   = {"L. Project Lost", "O. Not Relevant at all", "N. Not relevant at the moment"}
    PIPELINE_STAGES = {
        "A. Lead Generated", "B. Sales Qualified Leads", "C. Demo Done",
        "D. Feasibility", "E. Proposal/Commercials Sent", "F. Negotiations"
    }
    HOLD_STAGES   = {"M. Projects On Hold", "I. POC", "J. Invoice sent", "K. Amount Accrued"}

    @staticmethod
    def _won_df(df_deals: pd.DataFrame) -> pd.DataFrame:
        if df_deals.empty or "funnel_category" not in df_deals.columns:
            return pd.DataFrame()
        return df_deals[df_deals["funnel_category"] == "Won"]

    @staticmethod
    def _pipeline_df(df_deals: pd.DataFrame) -> pd.DataFrame:
        if df_deals.empty or "funnel_category" not in df_deals.columns:
            return pd.DataFrame()
        return df_deals[df_deals["funnel_category"] == "Pipeline"]

    @staticmethod
    def _lost_df(df_deals: pd.DataFrame) -> pd.DataFrame:
        if df_deals.empty or "funnel_category" not in df_deals.columns:
            return pd.DataFrame()
        return df_deals[df_deals["funnel_category"] == "Lost"]

    # ─────────────────────────────────────────────────────────────────────────
    # 1. GLOBAL METRICS SUMMARY (dashboard cards)
    # ─────────────────────────────────────────────────────────────────────────
    @staticmethod
    def calculate_metrics_summary(df_deals: pd.DataFrame, df_work_orders: pd.DataFrame) -> MetricsSummary:
        won_deals  = QueryEngine._won_df(df_deals)
        lost_deals = QueryEngine._lost_df(df_deals)
        pipe_deals = QueryEngine._pipeline_df(df_deals)

        # Revenue = total deal_value of Won deals
        won_rev = float(won_deals["deal_value"].sum()) if not won_deals.empty else 0.0

        # Pipeline = total deal_value of active pipeline deals
        pipeline_val = float(pipe_deals["deal_value"].sum()) if not pipe_deals.empty else 0.0

        total_deals = len(df_deals)
        closed_total = len(won_deals) + len(lost_deals)
        win_rate = (len(won_deals) / closed_total * 100.0) if closed_total > 0 else 0.0
        avg_deal_sz = float(df_deals["deal_value"].mean()) if not df_deals.empty else 0.0

        total_wo = len(df_work_orders)

        # Overdue/Delayed Work Orders
        delayed_count = 0
        if not df_work_orders.empty and "execution_status" in df_work_orders.columns:
            stuck = df_work_orders["execution_status"].isin(["Pause / Struck", "Pending Client"])
            overdue_mask = pd.Series([False] * len(df_work_orders), index=df_work_orders.index)
            if "probable_end_date" in df_work_orders.columns:
                today = pd.Timestamp(datetime.now().date())
                end_dates = pd.to_datetime(df_work_orders["probable_end_date"], errors="coerce")
                not_complete = ~df_work_orders["execution_status"].isin(["Completed"])
                overdue_mask = (end_dates < today) & not_complete & end_dates.notna()
            delayed_count = int((stuck | overdue_mask).sum())

        # Average completion days
        avg_completion = 0.0
        if not df_work_orders.empty:
            completed_wo = df_work_orders[df_work_orders.get("execution_status", pd.Series()) == "Completed"].copy() \
                if "execution_status" in df_work_orders.columns else pd.DataFrame()
            if not completed_wo.empty and "probable_start_date" in completed_wo.columns and "data_delivery_date" in completed_wo.columns:
                starts = pd.to_datetime(completed_wo["probable_start_date"], errors="coerce")
                ends   = pd.to_datetime(completed_wo["data_delivery_date"], errors="coerce")
                durations = (ends - starts).dt.days.dropna()
                durations = durations[durations >= 0]
                avg_completion = float(durations.mean()) if len(durations) > 0 else 0.0

        # Total receivables
        ar_total = 0.0
        if not df_work_orders.empty and "amount_receivable" in df_work_orders.columns:
            ar_total = float(df_work_orders["amount_receivable"].sum())

        alignment = QueryEngine.calculate_sales_execution_alignment(df_deals, df_work_orders)

        return MetricsSummary(
            total_revenue=round(won_rev, 2),
            closed_won_revenue=round(won_rev, 2),
            pipeline_value=round(pipeline_val, 2),
            total_deals_count=total_deals,
            win_rate_percentage=round(win_rate, 1),
            avg_deal_size=round(avg_deal_sz, 2),
            total_work_orders_count=total_wo,
            delayed_work_orders_count=delayed_count,
            avg_completion_days=round(avg_completion, 1),
            sales_execution_alignment_rate=round(alignment["alignment_rate"], 1)
        )

    # ─────────────────────────────────────────────────────────────────────────
    # 2. PIPELINE HEALTH (stage funnel)
    # ─────────────────────────────────────────────────────────────────────────
    @staticmethod
    def get_pipeline_health(df_deals: pd.DataFrame) -> Dict[str, Any]:
        if df_deals.empty or "deal_stage" not in df_deals.columns:
            return {"stages": {}, "total_pipeline": 0.0, "weighted_pipeline": 0.0, "stage_breakdown": []}

        pipe_df = QueryEngine._pipeline_df(df_deals).copy()
        won_df  = QueryEngine._won_df(df_deals).copy()

        # Probability by closure_probability label
        prob_map = {"High": 0.80, "Medium": 0.50, "Low": 0.20, "Unknown": 0.30}
        if "closure_probability" in pipe_df.columns:
            pipe_df["probability"] = pipe_df["closure_probability"].map(prob_map).fillna(0.30)
        else:
            pipe_df["probability"] = 0.30

        pipe_df["weighted_value"] = pipe_df["deal_value"] * pipe_df["probability"]

        total_pipeline  = float(pipe_df["deal_value"].sum())
        weighted_pipeline = float(pipe_df["weighted_value"].sum())

        stage_gb = pipe_df.groupby("deal_stage").agg(
            count=("item_id", "count"),
            total_val=("deal_value", "sum"),
            weighted_val=("weighted_value", "sum")
        ).reset_index()

        stage_breakdown = []
        for _, row in stage_gb.iterrows():
            stage_breakdown.append({
                "stage": row["deal_stage"],
                "count": int(row["count"]),
                "value": float(row["total_val"]),
                "weighted_value": float(row["weighted_val"])
            })

        # Sort by stage letter (A first)
        stage_breakdown.sort(key=lambda x: x["stage"])

        return {
            "total_pipeline": round(total_pipeline, 2),
            "weighted_pipeline": round(weighted_pipeline, 2),
            "open_deals_count": len(pipe_df),
            "won_deals_count": len(won_df),
            "stage_breakdown": stage_breakdown
        }

    # ─────────────────────────────────────────────────────────────────────────
    # 3. REVENUE BY SECTOR (from Work Orders billing data)
    # ─────────────────────────────────────────────────────────────────────────
    @staticmethod
    def get_revenue_by_sector(df_deals: pd.DataFrame, df_work_orders: pd.DataFrame = None) -> List[Dict[str, Any]]:
        results = []

        # Revenue from Work Orders (actual billed amounts = ground truth)
        if df_work_orders is not None and not df_work_orders.empty and "sector" in df_work_orders.columns:
            wo_sector = df_work_orders.groupby("sector").agg(
                wo_count=("item_id", "count"),
                billed_excl=("billed_excl_gst", "sum"),
                billed_incl=("billed_incl_gst", "sum"),
                collected=("collected_amount", "sum"),
                receivable=("amount_receivable", "sum")
            ).reset_index()

            grand_billed = float(wo_sector["billed_excl"].sum())

            for _, row in wo_sector.iterrows():
                billed = float(row["billed_excl"])
                share = (billed / grand_billed * 100.0) if grand_billed > 0 else 0.0
                results.append({
                    "sector": row["sector"],
                    "work_orders_count": int(row["wo_count"]),
                    "billed_excl_gst": round(billed, 2),
                    "billed_incl_gst": round(float(row["billed_incl"]), 2),
                    "collected_amount": round(float(row["collected"]), 2),
                    "outstanding_receivable": round(float(row["receivable"]), 2),
                    "revenue_share_pct": round(share, 1)
                })
            results.sort(key=lambda x: x["billed_excl_gst"], reverse=True)
        elif not df_deals.empty and "sector" in df_deals.columns:
            # Fallback: use deal values from Won deals
            won_df = QueryEngine._won_df(df_deals)
            if not won_df.empty:
                sector_gb = won_df.groupby("sector").agg(
                    count=("item_id", "count"),
                    revenue=("deal_value", "sum")
                ).reset_index()
                grand_rev = float(sector_gb["revenue"].sum())
                for _, row in sector_gb.iterrows():
                    rev = float(row["revenue"])
                    results.append({
                        "sector": row["sector"],
                        "work_orders_count": 0,
                        "billed_excl_gst": round(rev, 2),
                        "billed_incl_gst": 0.0,
                        "collected_amount": 0.0,
                        "outstanding_receivable": 0.0,
                        "revenue_share_pct": round((rev / grand_rev * 100.0) if grand_rev > 0 else 0.0, 1)
                    })
                results.sort(key=lambda x: x["billed_excl_gst"], reverse=True)

        return results

    # ─────────────────────────────────────────────────────────────────────────
    # 4. DELAYED / STUCK WORK ORDERS
    # ─────────────────────────────────────────────────────────────────────────
    @staticmethod
    def get_delayed_work_orders(df_work_orders: pd.DataFrame) -> pd.DataFrame:
        if df_work_orders.empty:
            return pd.DataFrame()

        stuck_mask = pd.Series([False] * len(df_work_orders), index=df_work_orders.index)
        if "execution_status" in df_work_orders.columns:
            stuck_mask = df_work_orders["execution_status"].isin(["Pause / Struck", "Pending Client"])

        overdue_mask = pd.Series([False] * len(df_work_orders), index=df_work_orders.index)
        if "probable_end_date" in df_work_orders.columns:
            today = pd.Timestamp(datetime.now().date())
            end_dates = pd.to_datetime(df_work_orders["probable_end_date"], errors="coerce")
            not_complete = ~df_work_orders.get("execution_status", pd.Series()).isin(["Completed"])
            overdue_mask = (end_dates < today) & not_complete & end_dates.notna()

        return df_work_orders[stuck_mask | overdue_mask].copy()

    # ─────────────────────────────────────────────────────────────────────────
    # 5. TOP DEALS (by value – Won or Pipeline)
    # ─────────────────────────────────────────────────────────────────────────
    @staticmethod
    def get_top_deals(df_deals: pd.DataFrame, top_n: int = 5) -> List[Dict[str, Any]]:
        if df_deals.empty or "deal_value" not in df_deals.columns:
            return []

        sorted_df = df_deals.sort_values("deal_value", ascending=False).head(top_n)
        res = []
        for _, row in sorted_df.iterrows():
            res.append({
                "deal_name": row.get("deal_name", "N/A"),
                "owner_code": row.get("owner_code", "N/A"),
                "client_code": row.get("client_code", "N/A"),
                "sector": row.get("sector", "N/A"),
                "deal_stage": row.get("deal_stage", "N/A"),
                "deal_status": row.get("deal_status", "N/A"),
                "deal_value": float(row.get("deal_value", 0)),
                "closure_probability": row.get("closure_probability", "N/A"),
                "tentative_close_date": row.get("tentative_close_date", ""),
            })
        return res

    # ─────────────────────────────────────────────────────────────────────────
    # 6. WORK ORDER FINANCIAL SUMMARY (AR, Collections, Billing)
    # ─────────────────────────────────────────────────────────────────────────
    @staticmethod
    def get_work_order_financial_summary(df_work_orders: pd.DataFrame) -> Dict[str, Any]:
        if df_work_orders.empty:
            return {}

        total_contract = float(df_work_orders.get("amount_excl_gst", pd.Series(dtype=float)).sum())
        total_billed   = float(df_work_orders.get("billed_excl_gst", pd.Series(dtype=float)).sum())
        total_collected = float(df_work_orders.get("collected_amount", pd.Series(dtype=float)).sum())
        total_receivable = float(df_work_orders.get("amount_receivable", pd.Series(dtype=float)).sum())
        total_to_bill  = float(df_work_orders.get("amount_to_bill", pd.Series(dtype=float)).sum())

        billing_rate = (total_billed / total_contract * 100.0) if total_contract > 0 else 0.0
        collection_rate = (total_collected / total_billed * 100.0) if total_billed > 0 else 0.0

        # By nature of work
        nature_summary = {}
        if "nature_of_work" in df_work_orders.columns:
            gb = df_work_orders.groupby("nature_of_work").agg(
                count=("item_id", "count"),
                billed=("billed_excl_gst", "sum"),
                collected=("collected_amount", "sum")
            ).to_dict("index")
            nature_summary = {k: {kk: round(float(vv), 2) if isinstance(vv, float) else int(vv) for kk, vv in v.items()} for k, v in gb.items()}

        # By software platform
        sw_summary = {}
        if "software_platform" in df_work_orders.columns:
            gb = df_work_orders.groupby("software_platform").agg(
                count=("item_id", "count"),
                billed=("billed_excl_gst", "sum")
            ).to_dict("index")
            sw_summary = {k: {kk: round(float(vv), 2) if isinstance(vv, float) else int(vv) for kk, vv in v.items()} for k, v in gb.items()}

        return {
            "total_contract_value_excl_gst": round(total_contract, 2),
            "total_billed_excl_gst": round(total_billed, 2),
            "total_collected_incl_gst": round(total_collected, 2),
            "total_accounts_receivable": round(total_receivable, 2),
            "total_unbilled_contract": round(total_to_bill, 2),
            "billing_rate_pct": round(billing_rate, 1),
            "collection_rate_pct": round(collection_rate, 1),
            "by_nature_of_work": nature_summary,
            "by_software_platform": sw_summary,
        }

    # ─────────────────────────────────────────────────────────────────────────
    # 7. OWNER PERFORMANCE (BD/KAM)
    # ─────────────────────────────────────────────────────────────────────────
    @staticmethod
    def get_owner_performance(df_deals: pd.DataFrame, df_work_orders: pd.DataFrame) -> List[Dict[str, Any]]:
        results = {}

        if not df_deals.empty and "owner_code" in df_deals.columns:
            for owner, grp in df_deals.groupby("owner_code"):
                won = grp[grp["funnel_category"] == "Won"] if "funnel_category" in grp.columns else pd.DataFrame()
                lost = grp[grp["funnel_category"] == "Lost"] if "funnel_category" in grp.columns else pd.DataFrame()
                pipe = grp[grp["funnel_category"] == "Pipeline"] if "funnel_category" in grp.columns else pd.DataFrame()
                total_closed = len(won) + len(lost)
                results[owner] = {
                    "owner_code": owner,
                    "total_deals": len(grp),
                    "won_deals": len(won),
                    "lost_deals": len(lost),
                    "pipeline_deals": len(pipe),
                    "win_rate_pct": round(len(won) / total_closed * 100, 1) if total_closed > 0 else 0.0,
                    "total_won_value": round(float(won["deal_value"].sum()), 2) if not won.empty else 0.0,
                    "pipeline_value": round(float(pipe["deal_value"].sum()), 2) if not pipe.empty else 0.0,
                    "work_orders": 0, "billed_excl_gst": 0.0, "collected_amount": 0.0
                }

        if not df_work_orders.empty and "owner_code" in df_work_orders.columns:
            for owner, grp in df_work_orders.groupby("owner_code"):
                if owner not in results:
                    results[owner] = {
                        "owner_code": owner, "total_deals": 0, "won_deals": 0, "lost_deals": 0,
                        "pipeline_deals": 0, "win_rate_pct": 0.0, "total_won_value": 0.0, "pipeline_value": 0.0
                    }
                results[owner]["work_orders"] = len(grp)
                results[owner]["billed_excl_gst"] = round(float(grp.get("billed_excl_gst", pd.Series(dtype=float)).sum()), 2)
                results[owner]["collected_amount"] = round(float(grp.get("collected_amount", pd.Series(dtype=float)).sum()), 2)

        sorted_results = sorted(results.values(), key=lambda x: x.get("total_won_value", 0), reverse=True)
        return sorted_results

    # ─────────────────────────────────────────────────────────────────────────
    # 8. SALES ↔ EXECUTION ALIGNMENT
    # ─────────────────────────────────────────────────────────────────────────
    @staticmethod
    def calculate_sales_execution_alignment(df_deals: pd.DataFrame, df_work_orders: pd.DataFrame) -> Dict[str, Any]:
        if df_deals.empty or df_work_orders.empty:
            return {
                "alignment_rate": 0.0,
                "matched_customers_count": 0,
                "sales_without_execution_count": 0,
                "sales_without_execution_customers": [],
                "execution_without_sales_count": 0
            }

        won_deals = QueryEngine._won_df(df_deals)
        won_clients = set(won_deals["client_code"].str.lower().unique()) if not won_deals.empty and "client_code" in won_deals.columns else set()
        wo_clients  = set(df_work_orders["customer_code"].str.lower().unique()) if "customer_code" in df_work_orders.columns else set()

        matched = won_clients & wo_clients
        sales_no_exec = won_clients - wo_clients
        exec_no_sales = wo_clients - won_clients

        alignment_rate = (len(matched) / len(won_clients) * 100.0) if len(won_clients) > 0 else 0.0

        return {
            "alignment_rate": round(alignment_rate, 1),
            "matched_customers_count": len(matched),
            "sales_without_execution_count": len(sales_no_exec),
            "sales_without_execution_customers": list(sales_no_exec),
            "execution_without_sales_count": len(exec_no_sales)
        }

    # ─────────────────────────────────────────────────────────────────────────
    # 9. DEAL FUNNEL BREAKDOWN (Open / Dead / Won counts by stage)
    # ─────────────────────────────────────────────────────────────────────────
    @staticmethod
    def get_deal_funnel_breakdown(df_deals: pd.DataFrame) -> Dict[str, Any]:
        if df_deals.empty:
            return {}

        summary = {
            "total": len(df_deals),
            "by_status": {},
            "by_funnel_category": {},
            "by_sector": {},
            "by_product_type": {}
        }

        if "deal_status" in df_deals.columns:
            summary["by_status"] = df_deals["deal_status"].value_counts().to_dict()

        if "funnel_category" in df_deals.columns:
            summary["by_funnel_category"] = df_deals["funnel_category"].value_counts().to_dict()

        if "sector" in df_deals.columns:
            summary["by_sector"] = df_deals["sector"].value_counts().to_dict()

        if "product_type" in df_deals.columns:
            summary["by_product_type"] = df_deals["product_type"].value_counts().to_dict()

        return summary

query_engine = QueryEngine()
