"""
API routes for preventive action management.
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from ..database import get_db
from ..models import PreventiveAction
from ..schemas import PreventiveActionCreate, PreventiveActionUpdate, PreventiveActionResponse
from ..services.roi_model import update_preventive_action_roi

router = APIRouter(prefix="/preventive-actions", tags=["preventive-actions"])


@router.post("/", response_model=PreventiveActionResponse, status_code=201)
def create_preventive_action(
    action: PreventiveActionCreate,
    db: Session = Depends(get_db)
):
    """
    Create a new preventive action.
    
    Automatically calculates ROI based on incident history.
    """
    db_action = PreventiveAction(**action.model_dump())
    db.add(db_action)
    db.commit()
    
    # calculate ROI
    db_action = update_preventive_action_roi(db, db_action)
    
    return db_action


@router.get("/", response_model=List[PreventiveActionResponse])
def list_preventive_actions(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """List all preventive actions"""
    actions = db.query(PreventiveAction).order_by(
        PreventiveAction.calculated_roi.desc()
    ).offset(skip).limit(limit).all()
    return actions


@router.get("/{action_id}", response_model=PreventiveActionResponse)
def get_preventive_action(
    action_id: int,
    db: Session = Depends(get_db)
):
    """Get a specific preventive action"""
    action = db.query(PreventiveAction).filter(PreventiveAction.id == action_id).first()
    if not action:
        raise HTTPException(status_code=404, detail="Preventive action not found")
    return action


@router.patch("/{action_id}", response_model=PreventiveActionResponse)
def update_preventive_action(
    action_id: int,
    action_update: PreventiveActionUpdate,
    db: Session = Depends(get_db)
):
    """Update a preventive action and recalculate ROI"""
    action = db.query(PreventiveAction).filter(PreventiveAction.id == action_id).first()
    if not action:
        raise HTTPException(status_code=404, detail="Preventive action not found")
    
    # update fields
    update_data = action_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(action, field, value)
    
    # recalculate ROI
    action = update_preventive_action_roi(db, action)
    
    return action


@router.delete("/{action_id}", status_code=204)
def delete_preventive_action(
    action_id: int,
    db: Session = Depends(get_db)
):
    """Delete a preventive action"""
    action = db.query(PreventiveAction).filter(PreventiveAction.id == action_id).first()
    if not action:
        raise HTTPException(status_code=404, detail="Preventive action not found")
    
    db.delete(action)
    db.commit()
    
    return None


@router.post("/{action_id}/recalculate-roi", response_model=PreventiveActionResponse)
def recalculate_roi(
    action_id: int,
    db: Session = Depends(get_db)
):
    """
    Manually trigger ROI recalculation for a preventive action.
    
    Useful when incident data has changed.
    """
    action = db.query(PreventiveAction).filter(PreventiveAction.id == action_id).first()
    if not action:
        raise HTTPException(status_code=404, detail="Preventive action not found")
    
    action = update_preventive_action_roi(db, action)
    
    return action

