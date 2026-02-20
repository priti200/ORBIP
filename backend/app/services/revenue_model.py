"""
Revenue loss calculation.

Calculates how much money was lost during an incident based on
service revenue, duration, and failure percentage.
"""

from ..models import Incident, Service
from ..config import settings


def calculate_revenue_loss(
    incident: Incident,
    service: Service
) -> float:
    """
    Calculate estimated revenue loss for an incident.
    
    Formula:
    estimated_revenue_loss = 
        (failure_percentage / 100) 
        × avg_revenue_per_hour 
        × (duration_minutes / 60)
    
    Args:
        incident: The incident record
        service: The service record
        
    Returns:
        Estimated revenue loss in dollars
    """
    failure_fraction = incident.failure_percentage / 100.0
    duration_hours = incident.duration_minutes / 60.0
    
    revenue_loss = (
        failure_fraction 
        * service.avg_revenue_per_hour 
        * duration_hours
    )
    
    return round(revenue_loss, 2)

