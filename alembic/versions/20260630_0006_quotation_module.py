"""quotation module

Revision ID: 20260630_0006
Revises: 20260626_0005
Create Date: 2026-06-30 00:00:00.000000
"""

from alembic import op
import sqlalchemy as sa


revision = "20260630_0006"
down_revision = "20260626_0005"
branch_labels = None
depends_on = None


def _table_names() -> set[str]:
    return set(sa.inspect(op.get_bind()).get_table_names())


def upgrade() -> None:
    tables = _table_names()

    if "quotations" not in tables:
        op.create_table(
            "quotations",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("quotation_number", sa.String(length=64), nullable=False),
            sa.Column("customer_id", sa.Integer(), nullable=False),
            sa.Column("converted_bill_id", sa.Integer(), nullable=True),
            sa.Column("customer_name", sa.String(length=255), nullable=False),
            sa.Column("customer_mobile", sa.String(length=20), nullable=False),
            sa.Column("customer_address", sa.String(length=500), nullable=True),
            sa.Column("status", sa.String(length=20), nullable=False, server_default="Draft"),
            sa.Column("notes", sa.Text(), nullable=True),
            sa.Column("rejection_reason", sa.Text(), nullable=True),
            sa.Column("total_amount", sa.Numeric(precision=12, scale=2), nullable=False, server_default="0"),
            sa.Column("approved_at", sa.DateTime(timezone=True), nullable=True),
            sa.Column("rejected_at", sa.DateTime(timezone=True), nullable=True),
            sa.Column("converted_at", sa.DateTime(timezone=True), nullable=True),
            sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
            sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
            sa.CheckConstraint("total_amount >= 0", name="ck_quotations_total_amount"),
            sa.CheckConstraint(
                "status IN ('Draft', 'Approved', 'Rejected', 'Converted')",
                name="ck_quotations_status",
            ),
            sa.ForeignKeyConstraint(["customer_id"], ["customers.id"], ondelete="RESTRICT"),
            sa.ForeignKeyConstraint(["converted_bill_id"], ["bills.id"], ondelete="SET NULL"),
        )
        op.create_index(op.f("ix_quotations_quotation_number"), "quotations", ["quotation_number"], unique=True)
        op.create_index(op.f("ix_quotations_customer_id"), "quotations", ["customer_id"], unique=False)
        op.create_index(op.f("ix_quotations_converted_bill_id"), "quotations", ["converted_bill_id"], unique=False)
        op.create_index(op.f("ix_quotations_created_at"), "quotations", ["created_at"], unique=False)
        op.create_index(
            "ix_quotations_customer_status",
            "quotations",
            ["customer_id", "status"],
            unique=False,
        )

    if "quotation_items" not in tables:
        op.create_table(
            "quotation_items",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("quotation_id", sa.Integer(), nullable=False),
            sa.Column("product_id", sa.Integer(), nullable=False),
            sa.Column("product_name", sa.String(length=255), nullable=False),
            sa.Column("quantity", sa.Integer(), nullable=False),
            sa.Column("rate", sa.Numeric(precision=12, scale=2), nullable=False),
            sa.Column("amount", sa.Numeric(precision=12, scale=2), nullable=False),
            sa.CheckConstraint("quantity > 0", name="ck_quotation_items_quantity"),
            sa.CheckConstraint("rate > 0", name="ck_quotation_items_rate"),
            sa.CheckConstraint("amount > 0", name="ck_quotation_items_amount"),
            sa.ForeignKeyConstraint(["quotation_id"], ["quotations.id"], ondelete="CASCADE"),
            sa.ForeignKeyConstraint(["product_id"], ["products.id"], ondelete="RESTRICT"),
        )
        op.create_index(op.f("ix_quotation_items_quotation_id"), "quotation_items", ["quotation_id"], unique=False)
        op.create_index(op.f("ix_quotation_items_product_id"), "quotation_items", ["product_id"], unique=False)


def downgrade() -> None:
    tables = _table_names()

    if "quotation_items" in tables:
        op.drop_index(op.f("ix_quotation_items_product_id"), table_name="quotation_items")
        op.drop_index(op.f("ix_quotation_items_quotation_id"), table_name="quotation_items")
        op.drop_table("quotation_items")

    if "quotations" in tables:
        op.drop_index("ix_quotations_customer_status", table_name="quotations")
        op.drop_index(op.f("ix_quotations_created_at"), table_name="quotations")
        op.drop_index(op.f("ix_quotations_converted_bill_id"), table_name="quotations")
        op.drop_index(op.f("ix_quotations_customer_id"), table_name="quotations")
        op.drop_index(op.f("ix_quotations_quotation_number"), table_name="quotations")
        op.drop_table("quotations")
