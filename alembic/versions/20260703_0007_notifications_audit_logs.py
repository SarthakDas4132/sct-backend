"""notification management and audit logs

Revision ID: 20260705_0011
Revises: 20260704_0010
Create Date: 2026-07-05 00:00:00.000000
"""

from alembic import op
import sqlalchemy as sa


revision = "20260705_0011"
down_revision = "20260704_0010"
branch_labels = None
depends_on = None


def _table_names() -> set[str]:
    return set(sa.inspect(op.get_bind()).get_table_names())


def upgrade() -> None:
    tables = _table_names()

    if "notifications" not in tables:
        op.create_table(
            "notifications",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("customer_id", sa.Integer(), nullable=True),
            sa.Column("title", sa.String(length=255), nullable=False),
            sa.Column("message", sa.Text(), nullable=False),
            sa.Column("notification_type", sa.String(length=20), nullable=False),
            sa.Column("module_name", sa.String(length=100), nullable=True),
            sa.Column("status", sa.String(length=20), nullable=False, server_default="Pending"),
            sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
            sa.Column("read_at", sa.DateTime(timezone=True), nullable=True),
            sa.CheckConstraint(
                "notification_type IN ('Email', 'SMS', 'WhatsApp', 'Push')",
                name="ck_notifications_notification_type",
            ),
            sa.CheckConstraint(
                "status IN ('Pending', 'Sent', 'Failed', 'Read')",
                name="ck_notifications_status",
            ),
            sa.ForeignKeyConstraint(["customer_id"], ["customers.id"], ondelete="SET NULL"),
        )
        op.create_index(op.f("ix_notifications_customer_id"), "notifications", ["customer_id"], unique=False)
        op.create_index(op.f("ix_notifications_module_name"), "notifications", ["module_name"], unique=False)
        op.create_index(
            "ix_notifications_module_status",
            "notifications",
            ["module_name", "status"],
            unique=False,
        )

    if "notification_templates" not in tables:
        op.create_table(
            "notification_templates",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("template_name", sa.String(length=150), nullable=False),
            sa.Column("subject", sa.String(length=255), nullable=True),
            sa.Column("message_template", sa.Text(), nullable=False),
            sa.Column("notification_type", sa.String(length=20), nullable=False),
            sa.Column("is_active", sa.Boolean(), nullable=False, server_default="true"),
            sa.CheckConstraint(
                "notification_type IN ('Email', 'SMS', 'WhatsApp', 'Push')",
                name="ck_notification_templates_notification_type",
            ),
        )
        op.create_index(
            op.f("ix_notification_templates_template_name"),
            "notification_templates",
            ["template_name"],
            unique=False,
        )
        op.create_index(
            "ix_notification_templates_name_type",
            "notification_templates",
            ["template_name", "notification_type"],
            unique=False,
        )

    if "notification_history" not in tables:
        op.create_table(
            "notification_history",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("notification_id", sa.Integer(), nullable=False),
            sa.Column("sent_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
            sa.Column("delivery_status", sa.String(length=50), nullable=False),
            sa.Column("remarks", sa.Text(), nullable=True),
            sa.ForeignKeyConstraint(["notification_id"], ["notifications.id"], ondelete="CASCADE"),
        )
        op.create_index(
            op.f("ix_notification_history_notification_id"),
            "notification_history",
            ["notification_id"],
            unique=False,
        )

    if "audit_logs" not in tables:
        op.create_table(
            "audit_logs",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("customer_id", sa.Integer(), nullable=True),
            sa.Column("module_name", sa.String(length=100), nullable=True),
            sa.Column("action", sa.String(length=100), nullable=False),
            sa.Column("entity_name", sa.String(length=100), nullable=True),
            sa.Column("entity_id", sa.String(length=100), nullable=True),
            sa.Column("request_method", sa.String(length=10), nullable=False),
            sa.Column("endpoint", sa.Text(), nullable=False),
            sa.Column("ip_address", sa.String(length=64), nullable=True),
            sa.Column("status_code", sa.Integer(), nullable=True),
            sa.Column("old_value", sa.JSON(), nullable=True),
            sa.Column("new_value", sa.JSON(), nullable=True),
            sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
            sa.ForeignKeyConstraint(["customer_id"], ["customers.id"], ondelete="SET NULL"),
        )
        op.create_index(op.f("ix_audit_logs_customer_id"), "audit_logs", ["customer_id"], unique=False)
        op.create_index(op.f("ix_audit_logs_module_name"), "audit_logs", ["module_name"], unique=False)
        op.create_index(op.f("ix_audit_logs_action"), "audit_logs", ["action"], unique=False)
        op.create_index(op.f("ix_audit_logs_entity_id"), "audit_logs", ["entity_id"], unique=False)
        op.create_index(
            "ix_audit_logs_module_created",
            "audit_logs",
            ["module_name", "created_at"],
            unique=False,
        )
        op.create_index("ix_audit_logs_action_created", "audit_logs", ["action", "created_at"], unique=False)


def downgrade() -> None:
    tables = _table_names()

    if "audit_logs" in tables:
        op.drop_index("ix_audit_logs_action_created", table_name="audit_logs")
        op.drop_index("ix_audit_logs_module_created", table_name="audit_logs")
        op.drop_index(op.f("ix_audit_logs_entity_id"), table_name="audit_logs")
        op.drop_index(op.f("ix_audit_logs_action"), table_name="audit_logs")
        op.drop_index(op.f("ix_audit_logs_module_name"), table_name="audit_logs")
        op.drop_index(op.f("ix_audit_logs_customer_id"), table_name="audit_logs")
        op.drop_table("audit_logs")

    if "notification_history" in tables:
        op.drop_index(op.f("ix_notification_history_notification_id"), table_name="notification_history")
        op.drop_table("notification_history")

    if "notification_templates" in tables:
        op.drop_index("ix_notification_templates_name_type", table_name="notification_templates")
        op.drop_index(op.f("ix_notification_templates_template_name"), table_name="notification_templates")
        op.drop_table("notification_templates")

    if "notifications" in tables:
        op.drop_index("ix_notifications_module_status", table_name="notifications")
        op.drop_index(op.f("ix_notifications_module_name"), table_name="notifications")
        op.drop_index(op.f("ix_notifications_customer_id"), table_name="notifications")
        op.drop_table("notifications")
