"""
Utility script to recalculate all metrics after config changes.

Run this after changing risk weights or other configuration.
"""

import sys
from pathlib import Path

# add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.database import SessionLocal
from app.services.business_logic import bulk_recalculate_incidents
from app.services.clustering import auto_assign_recurrence_groups
from app.models import PreventiveAction
from app.services.roi_model import update_preventive_action_roi


def main():
    """Recalculate all metrics"""
    db = SessionLocal()
    
    try:
        print("=" * 60)
        print("ORBIP Metrics Recalculation")
        print("=" * 60)
        
        # recalculate incidents
        print("\n1. Recalculating incident metrics...")
        incident_count = bulk_recalculate_incidents(db)
        print(f"   ✓ Recalculated {incident_count} incidents")
        
        # auto-assign recurrence groups
        print("\n2. Auto-assigning recurrence groups...")
        grouped_count = auto_assign_recurrence_groups(db)
        print(f"   ✓ Assigned groups to {grouped_count} incidents")
        
        # recalculate preventive action ROI
        print("\n3. Recalculating preventive action ROI...")
        actions = db.query(PreventiveAction).all()
        for action in actions:
            update_preventive_action_roi(db, action)
        print(f"   ✓ Recalculated ROI for {len(actions)} preventive actions")
        
        print("\n" + "=" * 60)
        print("✅ All metrics recalculated successfully!")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()


if __name__ == "__main__":
    main()

