"""
Seed database with sample data for testing and demonstration.
"""

from datetime import datetime, timedelta
import random
from app.database import SessionLocal, init_db
from app.models import Service, Incident, ChangeLog, PreventiveAction
from app.services.business_logic import process_incident
from app.services.roi_model import update_preventive_action_roi


def seed_database():
    """Populate database with realistic sample data"""
    
    print("Initializing database...")
    init_db()
    
    db = SessionLocal()
    
    try:
        # clear existing data
        print("Clearing existing data...")
        db.query(PreventiveAction).delete()
        db.query(ChangeLog).delete()
        db.query(Incident).delete()
        db.query(Service).delete()
        db.commit()
        
        # create services
        print("Creating services...")
        services = [
            Service(
                name="Payment Processing API",
                business_criticality_score=5,
                avg_revenue_per_hour=50000.0,
                sla_threshold_minutes=15
            ),
            Service(
                name="User Authentication Service",
                business_criticality_score=5,
                avg_revenue_per_hour=30000.0,
                sla_threshold_minutes=10
            ),
            Service(
                name="Product Catalog Service",
                business_criticality_score=4,
                avg_revenue_per_hour=20000.0,
                sla_threshold_minutes=30
            ),
            Service(
                name="Order Management System",
                business_criticality_score=5,
                avg_revenue_per_hour=45000.0,
                sla_threshold_minutes=20
            ),
            Service(
                name="Notification Service",
                business_criticality_score=2,
                avg_revenue_per_hour=5000.0,
                sla_threshold_minutes=60
            ),
            Service(
                name="Analytics Dashboard",
                business_criticality_score=3,
                avg_revenue_per_hour=10000.0,
                sla_threshold_minutes=45
            )
        ]
        
        for service in services:
            db.add(service)
        db.commit()
        
        print(f"Created {len(services)} services")
        
        # create incidents
        print("Creating incidents...")
        incident_count = 0
        
        # recurring database connection pool exhaustion
        for i in range(8):
            incident = Incident(
                service_id=services[0].id,  # Payment API
                severity=random.choice([3, 4]),
                start_time=datetime.utcnow() - timedelta(days=random.randint(1, 80)),
                duration_minutes=random.randint(20, 90),
                failure_percentage=random.randint(60, 100),
                raw_description="Database connection pool exhausted. Service degraded. Escalated after 15 minutes.",
                escalation_delay_minutes=15,
                root_cause_category="Database",
                recurrence_group_id="db_pool_exhaustion"
            )
            incident = process_incident(db, incident)
            db.add(incident)
            incident_count += 1
        
        # recurring auth service memory leak
        for i in range(6):
            incident = Incident(
                service_id=services[1].id,  # Auth Service
                severity=random.choice([2, 3]),
                start_time=datetime.utcnow() - timedelta(days=random.randint(1, 75)),
                duration_minutes=random.randint(30, 120),
                failure_percentage=random.randint(40, 80),
                raw_description="Memory leak causing service slowdown. Required restart. Human error in deployment.",
                escalation_delay_minutes=25,
                root_cause_category="Configuration",
                recurrence_group_id="auth_memory_leak"
            )
            incident = process_incident(db, incident)
            db.add(incident)
            incident_count += 1
        
        # network issues
        for i in range(4):
            incident = Incident(
                service_id=random.choice(services).id,
                severity=random.choice([2, 3]),
                start_time=datetime.utcnow() - timedelta(days=random.randint(1, 60)),
                duration_minutes=random.randint(10, 45),
                failure_percentage=random.randint(20, 60),
                raw_description="Network connectivity issues between services.",
                escalation_delay_minutes=random.randint(5, 20),
                root_cause_category="Network",
                recurrence_group_id="network_latency"
            )
            incident = process_incident(db, incident)
            db.add(incident)
            incident_count += 1
        
        # one-off incidents
        for i in range(15):
            incident = Incident(
                service_id=random.choice(services).id,
                severity=random.randint(1, 4),
                start_time=datetime.utcnow() - timedelta(days=random.randint(1, 90)),
                duration_minutes=random.randint(5, 180),
                failure_percentage=random.randint(10, 100),
                raw_description=f"Various operational issue #{i}",
                escalation_delay_minutes=random.randint(0, 30),
                root_cause_category=random.choice(["Hardware", "Deployment", "Configuration", "Unknown"]),
                recurrence_group_id=None
            )
            incident = process_incident(db, incident)
            db.add(incident)
            incident_count += 1
        
        db.commit()
        print(f"Created {incident_count} incidents")
        
        # create preventive actions
        print("Creating preventive actions...")
        actions = [
            PreventiveAction(
                incident_group_id="db_pool_exhaustion",
                action_description="Implement connection pool monitoring and auto-scaling",
                estimated_implementation_cost=15000.0,
                recurrence_reduction_percentage=80.0
            ),
            PreventiveAction(
                incident_group_id="auth_memory_leak",
                action_description="Fix memory leak in auth service and add memory monitoring",
                estimated_implementation_cost=25000.0,
                recurrence_reduction_percentage=90.0
            ),
            PreventiveAction(
                incident_group_id="network_latency",
                action_description="Upgrade network infrastructure and implement circuit breakers",
                estimated_implementation_cost=50000.0,
                recurrence_reduction_percentage=70.0
            )
        ]
        
        for action in actions:
            action = update_preventive_action_roi(db, action)
        
        print(f"Created {len(actions)} preventive actions")
        
        print("\n✅ Database seeded successfully!")
        print(f"   Services: {len(services)}")
        print(f"   Incidents: {incident_count}")
        print(f"   Preventive Actions: {len(actions)}")
        
    finally:
        db.close()


if __name__ == "__main__":
    seed_database()

