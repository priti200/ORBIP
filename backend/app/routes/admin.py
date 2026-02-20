"""
Admin and utility endpoints.
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text
from typing import Dict, Any

from ..database import get_db
from ..models import Service, Incident, PreventiveAction, ChangeLog
from ..services.business_logic import bulk_recalculate_incidents
from ..services.clustering import auto_assign_recurrence_groups, get_clustering_stats

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/stats")
def get_system_stats(db: Session = Depends(get_db)) -> Dict[str, Any]:
    """
    Get overall system statistics.
    
    Useful for monitoring and health checks.
    """
    service_count = db.query(Service).count()
    incident_count = db.query(Incident).count()
    action_count = db.query(PreventiveAction).count()
    change_count = db.query(ChangeLog).count()
    
    # get clustering stats
    clustering = get_clustering_stats(db)
    
    # calculate total revenue loss
    from sqlalchemy import func
    total_loss = db.query(func.sum(Incident.estimated_revenue_loss)).scalar() or 0
    
    # SLA breach stats
    total_incidents = db.query(Incident).count()
    sla_breaches = db.query(Incident).filter(Incident.sla_breach_flag == True).count()
    breach_rate = (sla_breaches / total_incidents * 100) if total_incidents > 0 else 0
    
    return {
        "database": {
            "services": service_count,
            "incidents": incident_count,
            "preventive_actions": action_count,
            "change_logs": change_count
        },
        "clustering": clustering,
        "financial": {
            "total_revenue_loss": round(total_loss, 2),
            "avg_loss_per_incident": round(total_loss / incident_count, 2) if incident_count > 0 else 0
        },
        "sla": {
            "total_incidents": total_incidents,
            "breaches": sla_breaches,
            "breach_rate_percentage": round(breach_rate, 2)
        }
    }


@router.post("/recalculate-all-incidents")
def recalculate_all_incidents(db: Session = Depends(get_db)) -> Dict[str, Any]:
    """
    Recalculate all incident metrics.
    
    Use this after changing risk scoring weights or other config.
    This can take a while for large datasets.
    """
    count = bulk_recalculate_incidents(db)
    
    return {
        "status": "success",
        "incidents_recalculated": count,
        "message": f"Successfully recalculated {count} incidents"
    }


@router.post("/auto-cluster-incidents")
def auto_cluster_incidents(db: Session = Depends(get_db)) -> Dict[str, Any]:
    """
    Automatically assign recurrence groups to incidents.
    
    Uses heuristics to group similar incidents together.
    """
    count = auto_assign_recurrence_groups(db)
    
    return {
        "status": "success",
        "incidents_updated": count,
        "message": f"Assigned recurrence groups to {count} incidents"
    }


@router.get("/config")
def get_current_config() -> Dict[str, Any]:
    """
    Get current configuration values.
    
    Shows the active risk weights and thresholds.
    """
    from ..config import settings
    
    return {
        "risk_weights": {
            "severity": settings.RISK_WEIGHT_SEVERITY,
            "escalation_delay": settings.RISK_WEIGHT_ESCALATION_DELAY,
            "recurrence": settings.RISK_WEIGHT_RECURRENCE,
            "sla_breach": settings.RISK_WEIGHT_SLA_BREACH,
            "criticality": settings.RISK_WEIGHT_CRITICALITY
        },
        "priority_thresholds": {
            "critical": settings.PRIORITY_CRITICAL_THRESHOLD,
            "high": settings.PRIORITY_HIGH_THRESHOLD,
            "medium": settings.PRIORITY_MEDIUM_THRESHOLD
        },
        "roi_thresholds": {
            "excellent": settings.ROI_EXCELLENT_THRESHOLD,
            "good": settings.ROI_GOOD_THRESHOLD,
            "fair": settings.ROI_FAIR_THRESHOLD
        },
        "business_logic": {
            "recurrence_lookback_days": settings.RECURRENCE_LOOKBACK_DAYS
        }
    }


@router.get("/health")
def health_check(db: Session = Depends(get_db)) -> Dict[str, str]:
    """
    Detailed health check.
    
    Verifies database connectivity and basic functionality.
    """
    try:
        # test database connection
        db.execute(text("SELECT 1"))
        
        # check if we have data
        service_count = db.query(Service).count()
        
        return {
            "status": "healthy",
            "database": "connected",
            "services_count": str(service_count)
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "error": str(e)
        }
