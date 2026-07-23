import asyncio
from app.services.monday_client import monday_client
from app.services.data_cleaner import data_cleaner
from app.services.query_engine import query_engine
from app.services.leadership_update import leadership_update_generator

async def test():
    deals_raw, wo_raw, is_mock = await monday_client.get_all_boards()
    df_d, df_wo = data_cleaner.clean_all(deals_raw, wo_raw)

    m = query_engine.calculate_metrics_summary(df_d, df_wo)
    pipe = query_engine.get_pipeline_health(df_d)
    sectors = query_engine.get_revenue_by_sector(df_d, df_wo)
    top5 = query_engine.get_top_deals(df_d, 5)
    fin = query_engine.get_work_order_financial_summary(df_wo)
    funnel = query_engine.get_deal_funnel_breakdown(df_d)

    print("=== DATA ===")
    print(f"  Deals: {len(df_d)} rows | WOs: {len(df_wo)} rows | Mock: {is_mock}")

    print("\n=== GLOBAL METRICS ===")
    print(f"  Won Revenue (excl GST): Rs. {m.closed_won_revenue:,.0f}")
    print(f"  Pipeline Value:         Rs. {m.pipeline_value:,.0f}")
    print(f"  Win Rate:               {m.win_rate_percentage}%")
    print(f"  Avg Deal Size:          Rs. {m.avg_deal_size:,.0f}")
    print(f"  Work Orders:            {m.total_work_orders_count} (delayed: {m.delayed_work_orders_count})")

    print("\n=== SECTOR REVENUE ===")
    for s in sectors[:5]:
        sec = s["sector"]
        billed = s["billed_excl_gst"]
        pct = s["revenue_share_pct"]
        print(f"  {sec}: Rs. {billed:,.0f} ({pct}%)")

    print("\n=== TOP DEALS ===")
    for t in top5[:3]:
        name = t["deal_name"]
        owner = t["owner_code"]
        val = t["deal_value"]
        stage = t["deal_stage"]
        print(f"  {name} | {owner} | Rs. {val:,.0f} | {stage}")

    print("\n=== FINANCIALS ===")
    print(f"  Total Contract: Rs. {fin['total_contract_value_excl_gst']:,.0f}")
    print(f"  Total Billed:   Rs. {fin['total_billed_excl_gst']:,.0f}")
    print(f"  Collected:      Rs. {fin['total_collected_incl_gst']:,.0f}")
    print(f"  AR Outstanding: Rs. {fin['total_accounts_receivable']:,.0f}")
    print(f"  Billing Rate:   {fin['billing_rate_pct']}%")
    print(f"  Collection Rate:{fin['collection_rate_pct']}%")

    print("\n=== DEAL FUNNEL ===")
    print("  ", funnel.get("by_funnel_category", {}))

    print("\n=== LEADERSHIP BRIEFING ===")
    briefing = await leadership_update_generator.generate_weekly_briefing()
    summary_safe = briefing.executive_summary[:250].encode("ascii","replace").decode("ascii")
    print(summary_safe)

    print("\n=== ALL TESTS PASSED ===")

asyncio.run(test())
