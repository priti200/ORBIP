"""
SLA breach detection and analysis.

Determines if an incident breached the SLA threshold.
"""

from ..models import Incident, Service


def check_sla_breach(
    incident: Incident,
    service: Service
) -> bool:
    """
    Check if incident duration exceeded SLA threshold.
    
    Args:
        incident: The incident record
        service: The service record
        
    Returns:
        True if SLA was breached, False otherwise
    """
    return incident.duration_minutes > service.sla_threshold_minutes


def calculate_breach_severity(
    incident: Incident,
    service: Service
) -> float:
    """
    Calculate how badly the SLA was breached.
    
    Returns the percentage over the threshold.
    For example, if threshold is 60 min and incident lasted 90 min,
    this returns 50.0 (50% over threshold).
    
    Args:
        incident: The incident record
        service: The service record
        
    Returns:
        Percentage over threshold, or 0 if no breach
    """
    if not check_sla_breach(incident, service):
        return 0.0
    
    overage = incident.duration_minutes - service.sla_threshold_minutes
    breach_percentage = (overage / service.sla_threshold_minutes) * 100.0
    
    return round(breach_percentage, 2)

