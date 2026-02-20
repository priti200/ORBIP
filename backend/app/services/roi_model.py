"""
ROI calculation for preventive actions.
"""

from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from ..models import PreventiveAction, Incident
from ..config import settings


def calculate_annual_loss_estimate(
    db: Session,
    incident_group_id: str,
    lookback_days: int = None
) -> float:
    """
    Calculate loss estimate for a recurrence group using required formula.

    Formula:
    annual_loss_estimate = recurrence_count * estimated_revenue_loss

    We apply it on group aggregates as:
    recurrence_count * avg_loss_per_incident == total_group_loss.
    """
    if lookback_days is None:
        lookback_days = settings.RECURRENCE_LOOKBACK_DAYS

    cutoff_date = datetime.utcnow() - timedelta(days=lookback_days)
    incidents = db.query(Incident).filter(
        Incident.recurrence_group_id == incident_group_id,
        Incident.start_time >= cutoff_date
    ).all()

    recurrence_count = len(incidents)
    if recurrence_count == 0:
        return 0.0

    total_loss = sum(incident.estimated_revenue_loss for incident in incidents)
    avg_loss = total_loss / recurrence_count
    return round(recurrence_count * avg_loss, 2)


def calculate_preventive_roi(
    annual_loss_estimate: float,
    implementation_cost: float,
    recurrence_reduction_percentage: float
) -> float:
    """
    Calculate ROI using the required formula.

    Formula:
    roi =
        (annual_loss_estimate * recurrence_reduction_percentage - implementation_cost)
        / implementation_cost
    """
    if implementation_cost <= 0:
        return 0.0

    reduction_fraction = recurrence_reduction_percentage / 100.0
    numerator = (annual_loss_estimate * reduction_fraction) - implementation_cost
    return round((numerator / implementation_cost) * 100.0, 2)


def get_roi_category(roi_percentage: float) -> str:
    """Convert ROI percentage to business category."""
    if roi_percentage >= settings.ROI_EXCELLENT_THRESHOLD:
        return "Excellent"
    if roi_percentage >= settings.ROI_GOOD_THRESHOLD:
        return "Good"
    if roi_percentage >= settings.ROI_FAIR_THRESHOLD:
        return "Fair"
    return "Poor"


def update_preventive_action_roi(
    db: Session,
    action: PreventiveAction
) -> PreventiveAction:
    """Recompute and persist ROI fields for a preventive action."""
    if action.id is None:
        db.add(action)
        db.flush()

    action.annual_loss_estimate = calculate_annual_loss_estimate(
        db=db,
        incident_group_id=action.incident_group_id
    )
    action.calculated_roi = calculate_preventive_roi(
        annual_loss_estimate=action.annual_loss_estimate,
        implementation_cost=action.estimated_implementation_cost,
        recurrence_reduction_percentage=action.recurrence_reduction_percentage
    )

    db.commit()
    db.refresh(action)
    return action
