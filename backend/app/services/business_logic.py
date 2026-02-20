"""
Core business logic orchestration.

This module ties together all the calculation services and applies
them when incidents are created or updated.
"""

from sqlalchemy.orm import Session
from ..models import Incident, Service
from . import revenue_model, sla_analysis, risk_scoring


def process_incident(
    db: Session,
    incident: Incident
) -> Incident:
    """
    Apply all business logic calculations to an incident.
    
    This calculates:
    - Revenue loss
    - SLA breach flag
    - Decision risk score
    
    Call this whenever an incident is created or updated.
    
    Args:
        db: Database session
        incident: The incident to process
        
    Returns:
        Updated incident with calculated fields
    """
    # get the service
    service = db.query(Service).filter(Service.id == incident.service_id).first()
    if not service:
        raise ValueError(f"Service {incident.service_id} not found")
    
    # calculate revenue loss
    incident.estimated_revenue_loss = revenue_model.calculate_revenue_loss(
        incident,
        service
    )
    
    # check SLA breach
    incident.sla_breach_flag = sla_analysis.check_sla_breach(
        incident,
        service
    )
    
    # calculate recurrence count
    recurrence_count = risk_scoring.get_recurrence_count(db, incident)
    
    # calculate risk score
    incident.decision_risk_score = risk_scoring.calculate_risk_score(
        incident,
        service,
        recurrence_count
    )
    
    return incident


def bulk_recalculate_incidents(db: Session) -> int:
    """
    Recalculate all incidents in the database.
    
    Useful when you change the risk scoring weights or other config.
    
    Args:
        db: Database session
        
    Returns:
        Number of incidents updated
    """
    incidents = db.query(Incident).all()
    
    for incident in incidents:
        process_incident(db, incident)
    
    db.commit()
    
    return len(incidents)

