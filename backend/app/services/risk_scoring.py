"""
Risk scoring engine.

Calculates decision risk scores using configurable weight factors.
"""

from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from ..models import Incident, Service
from ..config import settings


def get_recurrence_count(
    db: Session,
    incident: Incident,
    lookback_days: int = None
) -> int:
    """
    Count incidents in the same recurrence group within the lookback period.
    """
    if not incident.recurrence_group_id:
        return 0

    if lookback_days is None:
        lookback_days = settings.RECURRENCE_LOOKBACK_DAYS

    cutoff_date = datetime.utcnow() - timedelta(days=lookback_days)

    count = db.query(Incident).filter(
        Incident.recurrence_group_id == incident.recurrence_group_id,
        Incident.start_time >= cutoff_date
    ).count()

    # Include this incident for pre-persist calculation consistency.
    if incident.id is None and incident.start_time >= cutoff_date:
        count += 1

    return count


def calculate_risk_score(
    incident: Incident,
    service: Service,
    recurrence_count: int
) -> float:
    """
    Calculate the decision risk score.

    Formula:
    decision_risk_score =
        (severity_weight * severity)
        + (escalation_delay_minutes * escalation_weight)
        + (recurrence_count * recurrence_weight)
        + (sla_breach_flag * sla_breach_weight)
        + (business_criticality_score * criticality_weight)
    """
    score = 0.0
    score += settings.RISK_WEIGHT_SEVERITY * incident.severity
    score += settings.RISK_WEIGHT_ESCALATION_DELAY * incident.escalation_delay_minutes
    score += settings.RISK_WEIGHT_RECURRENCE * recurrence_count

    if incident.sla_breach_flag:
        score += settings.RISK_WEIGHT_SLA_BREACH

    score += settings.RISK_WEIGHT_CRITICALITY * service.business_criticality_score
    return round(score, 2)


def get_priority_category(risk_score: float) -> str:
    """Convert a risk score into priority band."""
    if risk_score >= settings.PRIORITY_CRITICAL_THRESHOLD:
        return "Critical"
    if risk_score >= settings.PRIORITY_HIGH_THRESHOLD:
        return "High"
    if risk_score >= settings.PRIORITY_MEDIUM_THRESHOLD:
        return "Medium"
    return "Low"
