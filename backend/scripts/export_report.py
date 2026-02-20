"""
Export executive report to JSON file.

Useful for archiving or external analysis.
"""

import sys
import json
from pathlib import Path
from datetime import datetime

# add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.database import SessionLocal
from sqlalchemy import func
from app.models import Incident, Service, PreventiveAction
from app.services.risk_scoring import get_priority_category


def generate_report(db, days=90):
    """Generate executive report"""
    from datetime import timedelta
    cutoff_date = datetime.utcnow() - timedelta(days=days)
    
    # top risks
    top_risks = db.query(
        Service.name,
        func.avg(Incident.decision_risk_score).label('avg_risk'),
        func.count(Incident.id).label('incident_count')
    ).join(
        Incident, Service.id == Incident.service_id
    ).filter(
        Incident.start_time >= cutoff_date
    ).group_by(
        Service.name
    ).order_by(
        func.avg(Incident.decision_risk_score).desc()
    ).limit(5).all()
    
    # total loss
    total_loss = db.query(
        func.sum(Incident.estimated_revenue_loss)
    ).filter(
        Incident.start_time >= cutoff_date
    ).scalar() or 0
    
    # SLA stats
    sla_stats = db.query(
        func.count(Incident.id).label('total'),
        func.sum(func.cast(Incident.sla_breach_flag, func.Integer())).label('breaches')
    ).filter(
        Incident.start_time >= cutoff_date
    ).first()
    
    # top ROI actions
    top_actions = db.query(PreventiveAction).order_by(
        PreventiveAction.calculated_roi.desc()
    ).limit(5).all()
    
    return {
        "report_date": datetime.utcnow().isoformat(),
        "period_days": days,
        "top_business_risks": [
            {
                "service_name": r.name,
                "avg_risk_score": round(r.avg_risk, 2),
                "incident_count": r.incident_count,
                "priority": get_priority_category(r.avg_risk)
            }
            for r in top_risks
        ],
        "financial_summary": {
            "total_revenue_loss": round(total_loss, 2),
            "avg_daily_loss": round(total_loss / days, 2)
        },
        "sla_performance": {
            "total_incidents": sla_stats.total or 0,
            "sla_breaches": sla_stats.breaches or 0,
            "breach_rate_percentage": round(
                (sla_stats.breaches or 0) / (sla_stats.total or 1) * 100, 2
            )
        },
        "top_roi_actions": [
            {
                "description": action.action_description,
                "estimated_cost": action.estimated_implementation_cost,
                "expected_roi_percentage": action.calculated_roi,
                "annual_savings": action.annual_loss_estimate
            }
            for action in top_actions
        ]
    }


def main():
    """Export report to file"""
    db = SessionLocal()
    
    try:
        print("Generating executive report...")
        report = generate_report(db, days=90)
        
        # create output filename with timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"executive_report_{timestamp}.json"
        
        # write to file
        with open(filename, 'w') as f:
            json.dump(report, f, indent=2)
        
        print(f"✅ Report exported to: {filename}")
        
        # print summary
        print("\n" + "=" * 60)
        print("EXECUTIVE SUMMARY")
        print("=" * 60)
        print(f"Total Revenue Loss: ${report['financial_summary']['total_revenue_loss']:,.2f}")
        print(f"SLA Breach Rate: {report['sla_performance']['breach_rate_percentage']}%")
        print(f"Top Risk Service: {report['top_business_risks'][0]['service_name'] if report['top_business_risks'] else 'N/A'}")
        print("=" * 60)
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()


if __name__ == "__main__":
    main()

