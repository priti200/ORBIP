"""
Incident clustering and similarity detection.

Groups similar incidents together to identify recurring patterns.
This is a simple implementation - can be enhanced with embeddings.
"""

from typing import List, Dict
from sqlalchemy.orm import Session
from ..models import Incident
import hashlib


def generate_recurrence_group_id(
    service_id: int,
    root_cause_category: str,
    severity: int
) -> str:
    """
    Generate a recurrence group ID based on incident characteristics.
    
    This is a simple heuristic approach. For production, you might want
    to use embeddings and similarity search.
    
    Args:
        service_id: The service ID
        root_cause_category: Root cause category
        severity: Incident severity
        
    Returns:
        A hash-based group ID
    """
    if not root_cause_category:
        return None
    
    # create a signature from key attributes
    signature = f"{service_id}_{root_cause_category.lower()}_{severity}"
    
    # generate short hash
    hash_obj = hashlib.md5(signature.encode())
    group_id = f"{root_cause_category.lower()}_{hash_obj.hexdigest()[:8]}"
    
    return group_id


def auto_assign_recurrence_groups(db: Session) -> int:
    """
    Automatically assign recurrence groups to incidents without one.
    
    This looks at incidents that don't have a recurrence_group_id
    and assigns them based on similarity heuristics.
    
    Args:
        db: Database session
        
    Returns:
        Number of incidents updated
    """
    # get incidents without recurrence group
    incidents = db.query(Incident).filter(
        Incident.recurrence_group_id.is_(None),
        Incident.root_cause_category.isnot(None)
    ).all()
    
    updated_count = 0
    
    for incident in incidents:
        group_id = generate_recurrence_group_id(
            incident.service_id,
            incident.root_cause_category,
            incident.severity
        )
        
        if group_id:
            incident.recurrence_group_id = group_id
            updated_count += 1
    
    db.commit()
    
    return updated_count


def find_similar_incidents(
    db: Session,
    incident: Incident,
    limit: int = 10
) -> List[Incident]:
    """
    Find incidents similar to the given one.
    
    Uses simple heuristics:
    - Same service
    - Same root cause category
    - Similar severity
    
    Args:
        db: Database session
        incident: The incident to find matches for
        limit: Maximum number of results
        
    Returns:
        List of similar incidents
    """
    query = db.query(Incident).filter(
        Incident.id != incident.id,
        Incident.service_id == incident.service_id
    )
    
    # filter by root cause if available
    if incident.root_cause_category:
        query = query.filter(
            Incident.root_cause_category == incident.root_cause_category
        )
    
    # filter by similar severity (±1)
    query = query.filter(
        Incident.severity >= incident.severity - 1,
        Incident.severity <= incident.severity + 1
    )
    
    # order by most recent first
    query = query.order_by(Incident.start_time.desc())
    
    return query.limit(limit).all()


def get_clustering_stats(db: Session) -> Dict:
    """
    Get statistics about incident clustering.
    
    Returns:
        Dictionary with clustering metrics
    """
    total_incidents = db.query(Incident).count()
    
    incidents_with_groups = db.query(Incident).filter(
        Incident.recurrence_group_id.isnot(None)
    ).count()
    
    # count unique groups
    unique_groups = db.query(Incident.recurrence_group_id).filter(
        Incident.recurrence_group_id.isnot(None)
    ).distinct().count()
    
    # find largest groups
    from sqlalchemy import func
    largest_groups = db.query(
        Incident.recurrence_group_id,
        func.count(Incident.id).label('count')
    ).filter(
        Incident.recurrence_group_id.isnot(None)
    ).group_by(
        Incident.recurrence_group_id
    ).order_by(
        func.count(Incident.id).desc()
    ).limit(5).all()
    
    return {
        "total_incidents": total_incidents,
        "incidents_with_groups": incidents_with_groups,
        "incidents_without_groups": total_incidents - incidents_with_groups,
        "unique_groups": unique_groups,
        "avg_group_size": incidents_with_groups / unique_groups if unique_groups > 0 else 0,
        "largest_groups": [
            {"group_id": g[0], "count": g[1]} 
            for g in largest_groups
        ]
    }

