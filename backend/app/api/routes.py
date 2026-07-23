import logging
from datetime import datetime
from fastapi import APIRouter, HTTPException, status
from app.models.schemas import QueryRequest, QueryResponse, LeadershipBriefing, BoardStatus
from app.services.insight_generator import insight_generator
from app.services.leadership_update import leadership_update_generator
from app.services.monday_client import monday_client
from app.services.data_cleaner import data_cleaner
from app.services.cache import cache

logger = logging.getLogger(__name__)

router = APIRouter()

@router.post("/chat", response_model=QueryResponse)
async def chat_endpoint(request: QueryRequest):
    """Answers natural language business questions using live Monday.com board data."""
    try:
        if not request.message.strip():
            raise HTTPException(status_code=400, detail="Query message cannot be empty")

        response = await insight_generator.process_user_query(
            message=request.message,
            selected_option=request.selected_option
        )
        return response
    except Exception as e:
        logger.error(f"Error handling chat query: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"An error occurred processing your request: {str(e)}"
        )

@router.get("/leadership-update", response_model=LeadershipBriefing)
async def get_leadership_briefing():
    """Generates a weekly executive leadership briefing."""
    try:
        briefing = await leadership_update_generator.generate_weekly_briefing()
        return briefing
    except Exception as e:
        logger.error(f"Error generating leadership update: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate leadership briefing: {str(e)}"
        )

@router.get("/boards/status", response_model=BoardStatus)
async def get_board_status():
    """Checks monday.com board connections and item counts."""
    try:
        deals_raw, work_orders_raw, is_mock = await monday_client.get_all_boards()
        df_deals, df_wo = data_cleaner.clean_all(deals_raw, work_orders_raw)

        return BoardStatus(
            deals_connected=True,
            work_orders_connected=True,
            deals_count=len(df_deals),
            work_orders_count=len(df_wo),
            is_mock=is_mock,
            last_fetched=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        )
    except Exception as e:
        logger.error(f"Error fetching board status: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/cache/clear")
async def clear_board_cache():
    """Clears in-memory board cache to force fresh live fetch from Monday API."""
    cache.clear()
    return {"message": "Board cache successfully cleared."}
