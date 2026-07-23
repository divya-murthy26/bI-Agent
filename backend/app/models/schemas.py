from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any

class QueryRequest(BaseModel):
    message: str = Field(..., description="Natural language query from user")
    conversation_id: Optional[str] = Field(default=None, description="Optional conversation context identifier")
    selected_option: Optional[str] = Field(default=None, description="Response choice if user answered a clarification prompt")

class ClarificationOption(BaseModel):
    id: str
    label: str
    description: str

class DataQualityReport(BaseModel):
    total_deals: int = 0
    total_work_orders: int = 0
    missing_close_dates: int = 0
    null_project_names: int = 0
    unparseable_currencies: int = 0
    duplicate_records: int = 0
    missing_sectors: int = 0
    warnings: List[str] = []
    data_health_score: float = 100.0  # Percentage estimate of data completeness

class MetricsSummary(BaseModel):
    total_revenue: float = 0.0
    closed_won_revenue: float = 0.0
    pipeline_value: float = 0.0
    total_deals_count: int = 0
    win_rate_percentage: float = 0.0
    avg_deal_size: float = 0.0
    total_work_orders_count: int = 0
    delayed_work_orders_count: int = 0
    avg_completion_days: float = 0.0
    sales_execution_alignment_rate: float = 0.0

class QueryResponse(BaseModel):
    answer: str
    is_ambiguous: bool = False
    clarification_prompt: Optional[str] = None
    clarifications: Optional[List[ClarificationOption]] = None
    data_quality: Optional[DataQualityReport] = None
    metrics_summary: Optional[MetricsSummary] = None
    suggested_followups: Optional[List[str]] = None
    raw_data_summary: Optional[Dict[str, Any]] = None

class LeadershipBriefing(BaseModel):
    generated_at: str
    executive_summary: str
    revenue_metrics: Dict[str, Any]
    pipeline_health: Dict[str, Any]
    top_deals: List[Dict[str, Any]]
    delayed_work_orders: List[Dict[str, Any]]
    sector_performance: List[Dict[str, Any]]
    key_risks: List[str]
    strategic_recommendations: List[str]
    data_quality_disclaimer: str

class BoardStatus(BaseModel):
    deals_connected: bool
    work_orders_connected: bool
    deals_count: int
    work_orders_count: int
    is_mock: bool
    last_fetched: str
