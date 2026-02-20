"""
Executive report generation endpoints.
"""

from datetime import datetime, timedelta
from typing import Any, Dict
from fastapi import APIRouter, Depends
from sqlalchemy import Integer, cast, func
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Incident, Service, PreventiveAction
from ..services.risk_scoring import get_priority_category
from ..services.roi_model import get_roi_category

router = APIRouter(prefix="/reports", tags=["reports"])


@router.get("/executive-summary")
def get_executive_summary(db: Session = Depends(get_db)) -> Dict[str, Any]:
    """
    Generate executive summary JSON with required sections.
    """
    quarter_days = 90
    current_cutoff = datetime.utcnow() - timedelta(days=quarter_days)
    previous_start = current_cutoff - timedelta(days=quarter_days)

    top_risks = (
        db.query(
            Service.name.label("service_name"),
            func.avg(Incident.decision_risk_score).label("avg_risk_score"),
            func.count(Incident.id).label("incident_count"),
            func.sum(Incident.estimated_revenue_loss).label("total_revenue_loss"),
        )
        .join(Incident, Service.id == Incident.service_id)
        .filter(Incident.start_time >= current_cutoff)
        .group_by(Service.name)
        .order_by(func.avg(Incident.decision_risk_score).desc())
        .limit(3)
        .all()
    )

    total_quarterly_loss = (
        db.query(func.coalesce(func.sum(Incident.estimated_revenue_loss), 0))
        .filter(Incident.start_time >= current_cutoff)
        .scalar()
    )

    current_sla = (
        db.query(
            func.count(Incident.id).label("total"),
            func.coalesce(func.sum(cast(Incident.sla_breach_flag, Integer)), 0).label("breaches"),
        )
        .filter(Incident.start_time >= current_cutoff)
        .first()
    )
    previous_sla = (
        db.query(
            func.count(Incident.id).label("total"),
            func.coalesce(func.sum(cast(Incident.sla_breach_flag, Integer)), 0).label("breaches"),
        )
        .filter(Incident.start_time >= previous_start, Incident.start_time < current_cutoff)
        .first()
    )

    current_breach_rate = (
        (current_sla.breaches / current_sla.total) * 100 if current_sla.total else 0.0
    )
    previous_breach_rate = (
        (previous_sla.breaches / previous_sla.total) * 100 if previous_sla.total else 0.0
    )
    trend_delta = current_breach_rate - previous_breach_rate
    trend_direction = "improving" if trend_delta < 0 else "worsening" if trend_delta > 0 else "stable"

    priority_rows = (
        db.query(
            Incident.recurrence_group_id.label("incident_group_id"),
            Service.name.label("service_name"),
            func.count(Incident.id).label("recurrence"),
            func.coalesce(func.sum(Incident.estimated_revenue_loss), 0).label("financial_impact"),
            func.coalesce(func.avg(Incident.decision_risk_score), 0).label("risk_score"),
        )
        .join(Service, Incident.service_id == Service.id)
        .filter(Incident.start_time >= current_cutoff, Incident.recurrence_group_id.isnot(None))
        .group_by(Incident.recurrence_group_id, Service.name)
        .order_by(func.coalesce(func.avg(Incident.decision_risk_score), 0).desc())
        .limit(5)
        .all()
    )

    roi_actions = (
        db.query(PreventiveAction)
        .order_by(PreventiveAction.calculated_roi.desc())
        .limit(5)
        .all()
    )

    return {
        "generated_at": datetime.utcnow().isoformat(),
        "period": {
            "label": "last_quarter",
            "days": quarter_days,
        },
        "top_3_business_risks": [
            {
                "service_name": row.service_name,
                "avg_risk_score": round(row.avg_risk_score or 0, 2),
                "incident_count": row.incident_count,
                "total_revenue_loss": round(row.total_revenue_loss or 0, 2),
                "priority_category": get_priority_category(row.avg_risk_score or 0),
            }
            for row in top_risks
        ],
        "total_quarterly_loss": round(total_quarterly_loss, 2),
        "sla_trend_summary": {
            "current_breach_rate_percentage": round(current_breach_rate, 2),
            "previous_breach_rate_percentage": round(previous_breach_rate, 2),
            "delta_percentage_points": round(trend_delta, 2),
            "trend": trend_direction,
        },
        "recommended_action_priority": [
            {
                "incident_group_id": row.incident_group_id,
                "service_name": row.service_name,
                "recurrence": row.recurrence,
                "financial_impact": round(row.financial_impact, 2),
                "risk_score": round(row.risk_score, 2),
                "priority_category": get_priority_category(row.risk_score),
            }
            for row in priority_rows
        ],
        "roi_backed_remediation_plan": [
            {
                "action_id": action.id,
                "incident_group_id": action.incident_group_id,
                "action_description": action.action_description,
                "estimated_implementation_cost": round(action.estimated_implementation_cost, 2),
                "annual_loss_estimate": round(action.annual_loss_estimate, 2),
                "recurrence_reduction_percentage": round(action.recurrence_reduction_percentage, 2),
                "calculated_roi_percentage": round(action.calculated_roi, 2),
                "roi_category": get_roi_category(action.calculated_roi),
            }
            for action in roi_actions
        ],
    }
