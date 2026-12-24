from __future__ import annotations

from enum import Enum

from pydantic import BaseModel


class ChartType(str, Enum):
    LINE = "line"
    BAR = "bar"
    HORIZONTAL_BAR = "horizontal_bar"
    PIE = "pie"
    DONUT = "donut"
    SCATTER = "scatter"
    HISTOGRAM = "histogram"
    BOX = "box"
    HEATMAP = "heatmap"
    MAP = "map"
    KPI_CARD = "kpi_card"
    TABLE = "table"


class ChartRecommendation(BaseModel):
    chart_type: ChartType

    x_axis: str | None = None

    y_axis: str | None = None

    title: str

    confidence: float

    reason: str
