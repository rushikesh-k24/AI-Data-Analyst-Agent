"""
AI Response Models

These models define the structured responses
returned by the AI validation layer.
"""

from __future__ import annotations

from pydantic import BaseModel, Field


class ValidationSuggestion(BaseModel):
    """
    One suggestion returned by the AI.
    """

    title: str

    description: str

    confidence: float


class ValidationResult(BaseModel):
    """
    Generic validation response.
    """

    approved: bool

    confidence: float

    suggestions: list[ValidationSuggestion] = Field(
        default_factory=list
    )

    warnings: list[str] = Field(
        default_factory=list
    )


class BusinessInsight(BaseModel):
    """
    One business insight.
    """

    title: str

    description: str

    priority: str

    confidence: float


class InsightResult(BaseModel):
    """
    Collection of AI-generated insights.
    """

    executive_summary: str

    insights: list[BusinessInsight] = Field(
        default_factory=list
    )

class ValidationPipelineResult(BaseModel):
    """
    Stores the complete AI validation
    pipeline output.
    """

    semantics: ValidationResult

    relationships: ValidationResult

    kpis: ValidationResult

    charts: ValidationResult

    blueprint: ValidationResult

    @property
    def is_valid(self) -> bool:
        return (
            self.semantics.approved
            and self.relationships.approved
            and self.kpis.approved
            and self.charts.approved
            and self.blueprint.approved
        )

class BusinessContext(BaseModel):
    """
    AI generated business understanding
    of the uploaded dataset.
    """

    domain: str

    confidence: float

    reason: str

    primary_measure: str | None = None

    primary_dimension: str | None = None

    time_dimension: str | None = None

    business_entities: list[str] = Field(
        default_factory=list
    )

    business_goal: str

    recommended_dashboard: str

class KPIPlanItem(BaseModel):
    """
    Represents one AI-selected KPI.
    """

    title: str

    column: str | None = None

    aggregation: str

    priority: int

    reason: str

    chart_hint: str | None = None

    format_hint: str | None = None


class KPIPlan(BaseModel):
    """
    AI generated KPI plan.
    """

    kpis: list[KPIPlanItem]


class AIPlanningResult(BaseModel):
    """
    Complete AI planning output.
    """

    business_context: BusinessContext

    kpi_plan: KPIPlan
