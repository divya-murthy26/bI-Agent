import logging
from typing import Dict, Any, Optional
from app.services.monday_client import monday_client
from app.services.data_cleaner import data_cleaner
from app.services.query_engine import query_engine
from app.services.llm_service import llm_service
from app.models.schemas import QueryResponse, DataQualityReport

logger = logging.getLogger(__name__)

class InsightGenerator:
    async def process_user_query(self, message: str, selected_option: Optional[str] = None) -> QueryResponse:
        """Complete functional flow: Fetch monday.com data -> Clean -> Analyze -> Generate Insights."""

        # 1. Ambiguity Check
        is_ambiguous, prompt, options = llm_service.check_ambiguity(message, selected_option)
        if is_ambiguous:
            return QueryResponse(
                answer="Your query can be answered from multiple business dimensions. Please choose an option below:",
                is_ambiguous=True,
                clarification_prompt=prompt,
                clarifications=options
            )

        # 2. Fetch Board Data
        deals_raw, work_orders_raw, is_mock = await monday_client.get_all_boards()

        # 3. Clean Data & Quality Audit
        df_deals, deals_dq = data_cleaner.process_deals_board(deals_raw)
        df_work_orders, wo_dq = data_cleaner.process_work_orders_board(work_orders_raw)

        # Combine warnings
        combined_warnings = deals_dq.warnings + wo_dq.warnings
        combined_dq = DataQualityReport(
            total_deals=deals_dq.total_deals,
            total_work_orders=wo_dq.total_work_orders,
            missing_close_dates=deals_dq.missing_close_dates,
            null_project_names=wo_dq.null_project_names,
            unparseable_currencies=deals_dq.unparseable_currencies + wo_dq.unparseable_currencies,
            duplicate_records=deals_dq.duplicate_records + wo_dq.duplicate_records,
            missing_sectors=deals_dq.missing_sectors + wo_dq.missing_sectors,
            warnings=combined_warnings,
            data_health_score=round((deals_dq.data_health_score + wo_dq.data_health_score) / 2.0, 1)
        )

        # 4. Perform Analytics
        metrics_summary = query_engine.calculate_metrics_summary(df_deals, df_work_orders)
        pipeline_health = query_engine.get_pipeline_health(df_deals)
        sector_performance = query_engine.get_revenue_by_sector(df_deals)
        top_deals = query_engine.get_top_deals(df_deals)

        analytics_payload = {
            "metrics": metrics_summary.dict(),
            "pipeline": pipeline_health,
            "sectors": sector_performance,
            "top_deals": top_deals,
            "is_mock_data": is_mock
        }

        # 5. LLM Synthesis
        answer = await llm_service.generate_response(
            user_query=message,
            analytics_data=analytics_payload,
            data_quality_warnings=combined_warnings,
            selected_option=selected_option
        )

        # Suggested follow-ups based on intent
        followups = [
            "Revenue by sector",
            "How many work orders are delayed?",
            "Top customers",
            "Compare sales and execution."
        ]

        return QueryResponse(
            answer=answer,
            is_ambiguous=False,
            data_quality=combined_dq,
            metrics_summary=metrics_summary,
            suggested_followups=followups,
            raw_data_summary={
                "deals_count": len(df_deals),
                "work_orders_count": len(df_work_orders),
                "is_mock": is_mock
            }
        )

insight_generator = InsightGenerator()
