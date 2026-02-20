"""
API routes for incident management.
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional

from ..database import get_db
from ..models import Incident, Service
from ..schemas import IncidentCreate, IncidentUpdate, IncidentResponse
from ..services.business_logic import process_incident
from ..services.extraction import extract_structured_fields
from ..services.clustering import generate_recurrence_group_id

router = APIRouter(prefix="/incidents", tags=["incidents"])


@router.post("/", response_model=IncidentResponse, status_code=201)
def create_incident(
    incident: IncidentCreate,
    db: Session = Depends(get_db)
):
    """
    Create a new incident.
    
    Automatically calculates revenue loss, SLA breach, and risk score.
    If raw_description is provided, extracts structured fields using AI.
    """
    # verify service exists
    service = db.query(Service).filter(Service.id == incident.service_id).first()
    if not service:
        raise HTTPException(status_code=404, detail="Service not found")
    
    # create incident
    db_incident = Incident(**incident.model_dump())
    
    # extract structured fields from description if available
    if db_incident.raw_description:
        extraction = extract_structured_fields(db_incident.raw_description)
        
        # only set if not already provided
        if db_incident.escalation_delay_minutes == 0:
            db_incident.escalation_delay_minutes = extraction["escalation_delay_minutes"]
        if not db_incident.root_cause_category:
            db_incident.root_cause_category = extraction["root_cause_category"]

    if not db_incident.recurrence_group_id and db_incident.root_cause_category:
        db_incident.recurrence_group_id = generate_recurrence_group_id(
            service_id=db_incident.service_id,
            root_cause_category=db_incident.root_cause_category,
            severity=db_incident.severity
        )
    
    # apply business logic calculations
    db_incident = process_incident(db, db_incident)
    
    db.add(db_incident)
    db.commit()
    db.refresh(db_incident)
    
    return db_incident


@router.get("/", response_model=List[IncidentResponse])
def list_incidents(
    service_id: Optional[int] = None,
    severity: Optional[int] = None,
    sla_breach: Optional[bool] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """List incidents with optional filters"""
    query = db.query(Incident)
    
    if service_id is not None:
        query = query.filter(Incident.service_id == service_id)
    if severity is not None:
        query = query.filter(Incident.severity == severity)
    if sla_breach is not None:
        query = query.filter(Incident.sla_breach_flag == sla_breach)
    
    incidents = query.order_by(Incident.start_time.desc()).offset(skip).limit(limit).all()
    return incidents


@router.get("/{incident_id}", response_model=IncidentResponse)
def get_incident(
    incident_id: int,
    db: Session = Depends(get_db)
):
    """Get a specific incident"""
    incident = db.query(Incident).filter(Incident.id == incident_id).first()
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")
    return incident


@router.patch("/{incident_id}", response_model=IncidentResponse)
def update_incident(
    incident_id: int,
    incident_update: IncidentUpdate,
    db: Session = Depends(get_db)
):
    """Update an incident and recalculate metrics"""
    incident = db.query(Incident).filter(Incident.id == incident_id).first()
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")
    
    # update fields
    update_data = incident_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(incident, field, value)
    
    # recalculate business logic
    incident = process_incident(db, incident)
    
    db.commit()
    db.refresh(incident)
    
    return incident


@router.delete("/{incident_id}", status_code=204)
def delete_incident(
    incident_id: int,
    db: Session = Depends(get_db)
):
    """Delete an incident"""
    incident = db.query(Incident).filter(Incident.id == incident_id).first()
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")
    
    db.delete(incident)
    db.commit()
    
    return None
