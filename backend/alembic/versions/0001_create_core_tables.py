"""create core orbip tables

Revision ID: 0001_create_core_tables
Revises: None
Create Date: 2026-02-19 00:00:00
"""

from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = "0001_create_core_tables"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "services",
        sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("business_criticality_score", sa.Integer(), nullable=False),
        sa.Column("avg_revenue_per_hour", sa.Float(), nullable=False),
        sa.Column("sla_threshold_minutes", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=True),
        sa.Column("updated_at", sa.DateTime(), nullable=True),
        sa.UniqueConstraint("name", name="uq_services_name"),
    )
    op.create_index("ix_services_id", "services", ["id"])
    op.create_index("ix_services_name", "services", ["name"])

    op.create_table(
        "incidents",
        sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
        sa.Column("service_id", sa.Integer(), nullable=False),
        sa.Column("severity", sa.Integer(), nullable=False),
        sa.Column("start_time", sa.DateTime(), nullable=False),
        sa.Column("duration_minutes", sa.Integer(), nullable=False),
        sa.Column("failure_percentage", sa.Float(), nullable=False),
        sa.Column("raw_description", sa.Text(), nullable=True),
        sa.Column("escalation_delay_minutes", sa.Integer(), nullable=True),
        sa.Column("root_cause_category", sa.String(length=255), nullable=True),
        sa.Column("recurrence_group_id", sa.String(length=255), nullable=True),
        sa.Column("estimated_revenue_loss", sa.Float(), nullable=True),
        sa.Column("sla_breach_flag", sa.Boolean(), nullable=True),
        sa.Column("decision_risk_score", sa.Float(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=True),
        sa.Column("updated_at", sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(["service_id"], ["services.id"]),
    )
    op.create_index("ix_incidents_id", "incidents", ["id"])
    op.create_index("ix_incidents_service_id", "incidents", ["service_id"])
    op.create_index("ix_incidents_start_time", "incidents", ["start_time"])
    op.create_index("ix_incidents_root_cause_category", "incidents", ["root_cause_category"])
    op.create_index("ix_incidents_recurrence_group_id", "incidents", ["recurrence_group_id"])
    op.create_index("ix_incidents_sla_breach_flag", "incidents", ["sla_breach_flag"])
    op.create_index("ix_incidents_decision_risk_score", "incidents", ["decision_risk_score"])

    op.create_table(
        "change_logs",
        sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
        sa.Column("service_id", sa.Integer(), nullable=False),
        sa.Column("change_type", sa.String(length=255), nullable=False),
        sa.Column("approval_time_minutes", sa.Integer(), nullable=False),
        sa.Column("rollback_ready", sa.Boolean(), nullable=True),
        sa.Column("change_outcome", sa.String(length=50), nullable=False),
        sa.Column("change_time", sa.DateTime(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(["service_id"], ["services.id"]),
    )
    op.create_index("ix_change_logs_id", "change_logs", ["id"])
    op.create_index("ix_change_logs_service_id", "change_logs", ["service_id"])
    op.create_index("ix_change_logs_change_time", "change_logs", ["change_time"])

    op.create_table(
        "preventive_actions",
        sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
        sa.Column("incident_group_id", sa.String(length=255), nullable=False),
        sa.Column("action_description", sa.Text(), nullable=False),
        sa.Column("estimated_implementation_cost", sa.Float(), nullable=False),
        sa.Column("recurrence_reduction_percentage", sa.Float(), nullable=False),
        sa.Column("calculated_roi", sa.Float(), nullable=True),
        sa.Column("annual_loss_estimate", sa.Float(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=True),
        sa.Column("updated_at", sa.DateTime(), nullable=True),
    )
    op.create_index("ix_preventive_actions_id", "preventive_actions", ["id"])
    op.create_index("ix_preventive_actions_incident_group_id", "preventive_actions", ["incident_group_id"])


def downgrade() -> None:
    op.drop_index("ix_preventive_actions_incident_group_id", table_name="preventive_actions")
    op.drop_index("ix_preventive_actions_id", table_name="preventive_actions")
    op.drop_table("preventive_actions")

    op.drop_index("ix_change_logs_change_time", table_name="change_logs")
    op.drop_index("ix_change_logs_service_id", table_name="change_logs")
    op.drop_index("ix_change_logs_id", table_name="change_logs")
    op.drop_table("change_logs")

    op.drop_index("ix_incidents_decision_risk_score", table_name="incidents")
    op.drop_index("ix_incidents_sla_breach_flag", table_name="incidents")
    op.drop_index("ix_incidents_recurrence_group_id", table_name="incidents")
    op.drop_index("ix_incidents_root_cause_category", table_name="incidents")
    op.drop_index("ix_incidents_start_time", table_name="incidents")
    op.drop_index("ix_incidents_service_id", table_name="incidents")
    op.drop_index("ix_incidents_id", table_name="incidents")
    op.drop_table("incidents")

    op.drop_index("ix_services_name", table_name="services")
    op.drop_index("ix_services_id", table_name="services")
    op.drop_table("services")
