from pydantic import BaseModel
from typing import List, Dict, Any

class SummaryResponse(BaseModel):
    records: int
    date_start: str
    date_end: str
    avg_temperature: float
    avg_rainfall: float
    avg_humidity: float
    avg_co2: float
    avg_sea_level: float

class InsightResponse(BaseModel):
    warming_trend_per_year: float
    rainfall_trend_per_year: float
    co2_trend_per_year: float
    anomaly_count: int
    hottest_year: int
    wettest_year: int
    driest_year: int
    correlation_temp_co2: float

class TrendPoint(BaseModel):
    date: str
    temperature: float
    rolling_temperature: float | None = None
    rainfall: float
    co2: float
    sea_level: float
    anomaly: bool | None = None

class ForecastPoint(BaseModel):
    year: int
    predicted_temperature: float

class PlotListResponse(BaseModel):
    plots: List[Dict[str, str]]

class DatasetPreviewResponse(BaseModel):
    columns: List[str]
    rows: List[Dict[str, Any]]
