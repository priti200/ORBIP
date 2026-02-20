"""
Analytics endpoints for business intelligence dashboards.
"""

from datetime import datetime, timedelta
from typing import Dict, List, Any
from fastapi import APIRouter, Depends
from sqlalchemy import Integer, cast, func
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Incident, Service, PreventiveAction
from ..schemas import (
    ServiceRiskRanking,
    SLAComplianceMetrics,
    FinancialImpactMetrics,
    ProblemPriorityItem,
    ROIAnalysisItem,
)
from ..services.risk_scoring import get_priority_category
from ..services.roi_model import get_roi_category

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/service-risk-ranking", response_model=List[ServiceRiskRanking])
def get_service_risk_ranking(db: Session = Depends(get_db)):
    """Return services sorted by average decision risk score."""
    results = (
        db.query(
            Service.id.label("service_id"),
            Service.name.label("service_name"),
            func.coalesce(func.avg(Incident.decision_risk_score), 0).label("avg_risk_score"),
            func.count(Incident.id).label("incident_count"),
            func.coalesce(func.sum(Incident.estimated_revenue_loss), 0).label("total_revenue_loss"),
        )
        .outerjoin(Incident, Service.id == Incident.service_id)
        .group_by(Service.id, Service.name)
        .order_by(func.coalesce(func.avg(Incident.decision_risk_score), 0).desc())
        .all()
    )

    return [
        ServiceRiskRanking(
            service_id=row.service_id,
            service_name=row.service_name,
            avg_risk_score=round(row.avg_risk_score, 2),
            incident_count=row.incident_count,
            total_revenue_loss=round(row.total_revenue_loss, 2),
        )
        for row in results
    ]


@router.get("/sla-compliance", response_model=List[SLAComplianceMetrics])
def get_sla_compliance(db: Session = Depends(get_db)):
    """Return SLA breach metrics per service."""
    results = (
        db.query(
            Service.id.label("service_id"),
            Service.name.label("service_name"),
            func.count(Incident.id).label("total_incidents"),
            func.coalesce(func.sum(cast(Incident.sla_breach_flag, Integer)), 0).label("sla_breaches"),
            func.avg(Incident.duration_minutes).label("avg_incident_duration"),
        )
        .outerjoin(Incident, Service.id == Incident.service_id)
        .group_by(Service.id, Service.name)
        .order_by(Service.name.asc())
        .all()
    )

    response: List[SLAComplianceMetrics] = []
    for row in results:
        breach_pct = 0.0
        if row.total_incidents > 0:
            breach_pct = (row.sla_breaches / row.total_incidents) * 100
        response.append(
            SLAComplianceMetrics(
                service_id=row.service_id,
                service_name=row.service_name,
                total_incidents=row.total_incidents,
                sla_breaches=row.sla_breaches,
                breach_percentage=round(breach_pct, 2),
                avg_breach_duration_minutes=round(row.avg_incident_duration, 2)
                if row.avg_incident_duration is not None
                else None,
            )
        )
    return response


@router.get("/financial-impact", response_model=List[FinancialImpactMetrics])
def get_financial_impact(db: Session = Depends(get_db)):
    """Return total revenue loss per service."""
    results = (
        db.query(
            Service.id.label("service_id"),
            Service.name.label("service_name"),
            func.coalesce(func.sum(Incident.estimated_revenue_loss), 0).label("total_revenue_loss"),
            func.count(Incident.id).label("incident_count"),
        )
        .outerjoin(Incident, Service.id == Incident.service_id)
        .group_by(Service.id, Service.name)
        .order_by(func.coalesce(func.sum(Incident.estimated_revenue_loss), 0).desc())
        .all()
    )

    response: List[FinancialImpactMetrics] = []
    for row in results:
        avg_loss = 0.0
        if row.incident_count > 0:
            avg_loss = row.total_revenue_loss / row.incident_count
        response.append(
            FinancialImpactMetrics(
                service_id=row.service_id,
                service_name=row.service_name,
                total_revenue_loss=round(row.total_revenue_loss, 2),
                incident_count=row.incident_count,
                avg_loss_per_incident=round(avg_loss, 2),
            )
        )
    return response


@router.get("/problem-priority-matrix", response_model=List[ProblemPriorityItem])
def get_problem_priority_matrix(db: Session = Depends(get_db)):
    """
    Return problem matrix rows with frequency, impact, risk, SLA breach % and priority.
    """
    results = (
        db.query(
            Incident.service_id,
            Service.name.label("service_name"),
            Incident.recurrence_group_id,
            func.count(Incident.id).label("frequency"),
            func.coalesce(func.sum(Incident.estimated_revenue_loss), 0).label("total_impact"),
            func.coalesce(func.avg(Incident.decision_risk_score), 0).label("avg_risk_score"),
            (func.coalesce(func.avg(cast(Incident.sla_breach_flag, Integer)), 0) * 100).label("sla_breach_percentage"),
        )
        .join(Service, Incident.service_id == Service.id)
        .filter(Incident.recurrence_group_id.isnot(None))
        .group_by(Incident.service_id, Service.name, Incident.recurrence_group_id)
        .order_by(func.coalesce(func.avg(Incident.decision_risk_score), 0).desc())
        .all()
    )

    return [
        ProblemPriorityItem(
            service_id=row.service_id,
            service_name=row.service_name,
            recurrence_group_id=row.recurrence_group_id,
            frequency=row.frequency,
            total_impact=round(row.total_impact, 2),
            sla_breach_percentage=round(row.sla_breach_percentage, 2),
            avg_risk_score=round(row.avg_risk_score, 2),
            priority_category=get_priority_category(row.avg_risk_score),
        )
        for row in results
    ]


@router.get("/roi-analysis", response_model=List[ROIAnalysisItem])
def get_roi_analysis(db: Session = Depends(get_db)):
    """Return preventive actions ranked by ROI."""
    actions = db.query(PreventiveAction).order_by(PreventiveAction.calculated_roi.desc()).all()
    return [
        ROIAnalysisItem(
            action_id=action.id,
            incident_group_id=action.incident_group_id,
            action_description=action.action_description,
            estimated_cost=action.estimated_implementation_cost,
            annual_loss_estimate=action.annual_loss_estimate,
            recurrence_reduction_percentage=action.recurrence_reduction_percentage,
            calculated_roi=action.calculated_roi,
            roi_category=get_roi_category(action.calculated_roi),
        )
        for action in actions
    ]


@router.get("/monthly-incident-trend")
def get_monthly_incident_trend(
    months: int = 6,
    db: Session = Depends(get_db)
) -> List[Dict[str, Any]]:
    """Return monthly incident count and loss trend for executive dashboard."""
    cutoff_date = datetime.utcnow() - timedelta(days=months * 31)
    
    # Fetch raw data and aggregate in Python to avoid SQLite/Postgres date function issues
    incidents = (
        db.query(Incident.start_time, Incident.estimated_revenue_loss)
        .filter(Incident.start_time >= cutoff_date)
        .all()
    )
    
    # Aggregate
    monthly_data = {}
    for incident in incidents:
        if not incident.start_time:
            continue
            
        month_key = incident.start_time.strftime("%Y-%m")
        if month_key not in monthly_data:
            monthly_data[month_key] = {"count": 0, "loss": 0.0}
            
        monthly_data[month_key]["count"] += 1
        monthly_data[month_key]["loss"] += (incident.estimated_revenue_loss or 0.0)

    # Convert to sorted list
    result = []
    for month in sorted(monthly_data.keys()):
        result.append({
            "month": month,
            "incident_count": monthly_data[month]["count"],
            "total_loss": round(monthly_data[month]["loss"], 2)
        })
        
    return result
