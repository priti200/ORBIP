"""
Database models for the platform.

Core tables:
- Services: tracks business services and their revenue/criticality
- Incidents: operational incidents with calculated risk scores
- ChangeLogs: change management history
- PreventiveActions: recommended fixes with ROI data
"""

from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime

Base = declarative_base()


class Service(Base):
    """
    Business service with revenue and SLA tracking.

    Each service has a criticality score (1-5) and revenue metrics
    so we can calculate financial impact when things go wrong.
    """
    __tablename__ = "services"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False, unique=True, index=True)
    business_criticality_score = Column(Integer, nullable=False)  # 1-5 scale
    avg_revenue_per_hour = Column(Float, nullable=False)  # used for loss calculation
    sla_threshold_minutes = Column(Integer, nullable=False)  # breach threshold
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # relationships
    incidents = relationship("Incident", back_populates="service", cascade="all, delete-orphan")
    change_logs = relationship("ChangeLog", back_populates="service", cascade="all, delete-orphan")


class Incident(Base):
    """
    Operational incident with risk scoring and financial impact.

    This is where we track what went wrong, how bad it was, and what it cost.
    The risk score and revenue loss are calculated automatically based on
    severity, duration, service criticality, and other factors.
    """
    __tablename__ = "incidents"
    
    id = Column(Integer, primary_key=True, index=True)
    service_id = Column(Integer, ForeignKey("services.id"), nullable=False, index=True)
    severity = Column(Integer, nullable=False)  # 1-4 scale
    start_time = Column(DateTime, nullable=False, index=True)
    duration_minutes = Column(Integer, nullable=False)
    failure_percentage = Column(Float, nullable=False)  # 0-100, how much of service was down
    raw_description = Column(Text, nullable=True)  # original incident text
    escalation_delay_minutes = Column(Integer, default=0)  # how long before escalation
    root_cause_category = Column(String(255), nullable=True, index=True)  # extracted by AI
    recurrence_group_id = Column(String(255), nullable=True, index=True)  # groups similar incidents
    estimated_revenue_loss = Column(Float, default=0.0)  # calculated field
    sla_breach_flag = Column(Boolean, default=False, index=True)  # calculated field
    decision_risk_score = Column(Float, default=0.0, index=True)  # calculated field
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # relationships
    service = relationship("Service", back_populates="incidents")


class ChangeLog(Base):
    """
    Change management tracking.

    Tracks deployments and config changes to correlate with incidents.
    """
    __tablename__ = "change_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    service_id = Column(Integer, ForeignKey("services.id"), nullable=False, index=True)
    change_type = Column(String(255), nullable=False)  # deployment, config, etc
    approval_time_minutes = Column(Integer, nullable=False)
    rollback_ready = Column(Boolean, default=False)  # did they have a rollback plan?
    change_outcome = Column(String(50), nullable=False)  # success or failure
    change_time = Column(DateTime, default=datetime.utcnow, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    # relationships
    service = relationship("Service", back_populates="change_logs")


class PreventiveAction(Base):
    """
    Recommended preventive action with ROI calculation.

    For recurring problems, we calculate the ROI of fixing them.
    This helps prioritize which fixes to invest in first.
    """
    __tablename__ = "preventive_actions"
    
    id = Column(Integer, primary_key=True, index=True)
    incident_group_id = Column(String(255), nullable=False, index=True)  # links to recurrence group
    action_description = Column(Text, nullable=False)  # what to do
    estimated_implementation_cost = Column(Float, nullable=False)  # how much it costs
    recurrence_reduction_percentage = Column(Float, nullable=False)  # expected improvement (0-100)
    calculated_roi = Column(Float, default=0.0)  # calculated field
    annual_loss_estimate = Column(Float, default=0.0)  # calculated field
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

