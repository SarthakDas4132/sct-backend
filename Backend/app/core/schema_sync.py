from sqlalchemy import inspect
from sqlalchemy.engine import Engine

from app.models.customer_qr import CustomerQR
from app.models.product import ProductImage, ProductQR, ProductSpecification
from app.models.warranty import CustomerProduct, Warranty, WarrantyClaim, WarrantyDocument


def _column_names(engine: Engine, table_name: str) -> set[str]:
    inspector = inspect(engine)
    return {column["name"] for column in inspector.get_columns(table_name)}


def _table_names(engine: Engine) -> set[str]:
    return set(inspect(engine).get_table_names())


def sync_legacy_product_schema(engine: Engine) -> None:
    """Bring legacy databases up to the current product schema without dropping data.

    The app historically bootstrapped tables with ``create_all`` and older databases may
    be missing the newer tractor catalog columns or child tables. This keeps existing
    records intact while adding the new product shape in place.
    """

    tables = _table_names(engine)

    if "products" in tables:
        existing_columns = _column_names(engine, "products")
        column_ddls = [
            ("description", "TEXT"),
            ("category", "VARCHAR(100)"),
            ("model_number", "VARCHAR(100)"),
            ("horse_power", "VARCHAR(50)"),
            ("fuel_type", "VARCHAR(50)"),
            ("warranty_period", "VARCHAR(100)"),
            ("is_deleted", "BOOLEAN NOT NULL DEFAULT false"),
        ]
        with engine.begin() as connection:
            for column_name, column_ddl in column_ddls:
                if column_name not in existing_columns:
                    connection.exec_driver_sql(
                        f'ALTER TABLE products ADD COLUMN IF NOT EXISTS "{column_name}" {column_ddl}'
                    )

            connection.exec_driver_sql(
                "CREATE INDEX IF NOT EXISTS ix_products_category ON products (category)"
            )
            connection.exec_driver_sql(
                "CREATE INDEX IF NOT EXISTS ix_products_model_number ON products (model_number)"
            )

    # Create the new child tables if a legacy database does not have them yet.
    if "product_images" not in tables:
        ProductImage.__table__.create(bind=engine, checkfirst=True)
    if "product_specifications" not in tables:
        ProductSpecification.__table__.create(bind=engine, checkfirst=True)
    if "product_qr" not in tables:
        ProductQR.__table__.create(bind=engine, checkfirst=True)


def sync_legacy_warranty_schema(engine: Engine) -> None:
    """Add warranty workflow tables and columns without replacing existing data."""

    tables = _table_names(engine)

    if "warranties" in tables:
        existing_columns = _column_names(engine, "warranties")
        with engine.begin() as connection:
            if "warranty_number" not in existing_columns:
                connection.exec_driver_sql(
                    "ALTER TABLE warranties ADD COLUMN IF NOT EXISTS warranty_number VARCHAR(32)"
                )
            connection.exec_driver_sql(
                "CREATE UNIQUE INDEX IF NOT EXISTS ix_warranties_warranty_number ON warranties (warranty_number)"
            )

    if "warranty_claims" not in tables:
        WarrantyClaim.__table__.create(bind=engine, checkfirst=True)
    if "warranty_documents" not in tables:
        WarrantyDocument.__table__.create(bind=engine, checkfirst=True)
    if "customer_products" not in tables:
        CustomerProduct.__table__.create(bind=engine, checkfirst=True)


def sync_legacy_customer_schema(engine: Engine) -> None:
    """Add customer QR table without disturbing existing customer records."""

    tables = _table_names(engine)
    if "customer_qr" not in tables:
        CustomerQR.__table__.create(bind=engine, checkfirst=True)
