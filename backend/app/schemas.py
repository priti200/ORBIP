"""
Pydantic schemas for API request/response validation.
"""

from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime
from typing import Optional


# --- Service Schemas ---
class ServiceBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    business_criticality_score: int = Field(..., ge=1, le=5)
    avg_revenue_per_hour: float = Field(..., ge=0)
    sla_threshold_minutes: int = Field(..., ge=0)


class ServiceCreate(ServiceBase):
    pass


class ServiceUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    business_criticality_score: Optional[int] = Field(None, ge=1, le=5)
    avg_revenue_per_hour: Optional[float] = Field(None, ge=0)
    sla_threshold_minutes: Optional[int] = Field(None, ge=0)


class ServiceResponse(ServiceBase):
    id: int
    created_at: datetime
    updated_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


# --- Incident Schemas ---
class IncidentBase(BaseModel):
    service_id: int
    severity: int = Field(..., ge=1, le=4)
    start_time: datetime
    duration_minutes: int = Field(..., ge=0)
    failure_percentage: float = Field(..., ge=0, le=100)
    raw_description: Optional[str] = None
    escalation_delay_minutes: int = Field(default=0, ge=0)
    root_cause_category: Optional[str] = None
    recurrence_group_id: Optional[str] = None


class IncidentCreate(IncidentBase):
    pass


class IncidentUpdate(BaseModel):
    severity: Optional[int] = Field(None, ge=1, le=4)
    duration_minutes: Optional[int] = Field(None, ge=0)
    failure_percentage: Optional[float] = Field(None, ge=0, le=100)
    raw_description: Optional[str] = None
    escalation_delay_minutes: Optional[int] = Field(None, ge=0)
    root_cause_category: Optional[str] = None
    recurrence_group_id: Optional[str] = None


class IncidentResponse(IncidentBase):
    id: int
    estimated_revenue_loss: float
    sla_breach_flag: bool
    decision_risk_score: float
    created_at: datetime
    updated_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


# --- ChangeLog Schemas ---
class ChangeLogBase(BaseModel):
    service_id: int
    change_type: str = Field(..., min_length=1, max_length=255)
    approval_time_minutes: int = Field(..., ge=0)
    rollback_ready: bool = False
    change_outcome: str = Field(..., pattern="^(success|failure)$")  # must be "success" or "failure"


class ChangeLogCreate(ChangeLogBase):
    pass


class ChangeLogResponse(ChangeLogBase):
    id: int
    change_time: datetime
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


# --- PreventiveAction Schemas ---
class PreventiveActionBase(BaseModel):
    incident_group_id: str = Field(..., min_length=1)
    action_description: str = Field(..., min_length=1)
    estimated_implementation_cost: float = Field(..., ge=0)
    recurrence_reduction_percentage: float = Field(..., ge=0, le=100)


class PreventiveActionCreate(PreventiveActionBase):
    pass


class PreventiveActionUpdate(BaseModel):
    action_description: Optional[str] = Field(None, min_length=1)
    estimated_implementation_cost: Optional[float] = Field(None, ge=0)
    recurrence_reduction_percentage: Optional[float] = Field(None, ge=0, le=100)


class PreventiveActionResponse(PreventiveActionBase):
    id: int
    calculated_roi: float
    annual_loss_estimate: float
    created_at: datetime
    updated_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


# Analytics Response Schemas
class ServiceRiskRanking(BaseModel):
    service_id: int
    service_name: str
    avg_risk_score: float
    incident_count: int
    total_revenue_loss: float


class SLAComplianceMetrics(BaseModel):
    service_id: int
    service_name: str
    total_incidents: int
    sla_breaches: int
    breach_percentage: float
    avg_breach_duration_minutes: Optional[float]


class FinancialImpactMetrics(BaseModel):
    service_id: int
    service_name: str
    total_revenue_loss: float
    incident_count: int
    avg_loss_per_incident: float


class ProblemPriorityItem(BaseModel):
    service_id: int
    service_name: str
    recurrence_group_id: str
    frequency: int
    total_impact: float
    sla_breach_percentage: float
    avg_risk_score: float
    priority_category: str  # Critical, High, Medium, Low


class ROIAnalysisItem(BaseModel):
    action_id: int
    incident_group_id: str
    action_description: str
    estimated_cost: float
    annual_loss_estimate: float
    recurrence_reduction_percentage: float
    calculated_roi: float
    roi_category: str  # Excellent, Good, Fair, Poor
