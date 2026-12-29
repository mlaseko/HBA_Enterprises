import os
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import sessionmaker, DeclarativeBase
from .config import DATABASE_URL

url = DATABASE_URL
if url.startswith("postgres://"):
    url = url.replace("postgres://", "postgresql+psycopg://", 1)
elif url.startswith("postgresql://"):
    url = url.replace("postgresql://", "postgresql+psycopg://", 1)
if url.startswith("sqlite"):
    os.makedirs("./data", exist_ok=True)
    engine = create_engine(url, connect_args={"check_same_thread": False})
else:
    engine = create_engine(url, pool_pre_ping=True, pool_size=5, max_overflow=5)

SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# Columns added to tables that already exist in production. create_all() only creates missing tables, so each new column
# is listed here with the SQL that adds it (SQLite and Postgres both accept ADD COLUMN ... DEFAULT) and migrate() applies
# the missing ones at startup. Prefer a new table when you can; when a column is the right model, add it here too.
COLUMN_MIGRATIONS = [
    ("cartons", "order_id", "INTEGER"),  # the order whose packing list made the box (packing_list.py)
    ("cartons", "box_no", "INTEGER NOT NULL DEFAULT 0"),  # the shop's box number on that order: "KH-002 · Box 3 of 12"
    ("suppliers", "one_order", "BOOLEAN NOT NULL DEFAULT FALSE"),  # one order for all the shop's quotations (else one per quotation)
    ("orders", "baseline", "TEXT NOT NULL DEFAULT ''"),
    ("orders", "title", "VARCHAR(80) NOT NULL DEFAULT ''"),  # the order's short description, shown after its number
    ("orders", "plan_slot", "VARCHAR(12) NOT NULL DEFAULT ''"),  # the container plan: '' auto, 'lcl', 'c1'…
    ("orders", "shipment_id", "INTEGER"),  # the planned shipment the order goes on
    ("projects", "lcl_rate", "FLOAT NOT NULL DEFAULT 0"),  # LCL price per CBM, CNY
    ("projects", "plan_split", "BOOLEAN NOT NULL DEFAULT TRUE"),  # the container plan may split an order
    ("project_lists", "rate", "FLOAT NOT NULL DEFAULT 0"),  # a container's freight price, CNY
    ("project_lists", "code", "VARCHAR(20) NOT NULL DEFAULT ''"),  # a category's HS code (shipping manifest)
    ("shipments", "shipper", "TEXT NOT NULL DEFAULT ''"),  # the shipping manifest's parties ('' = defaults)
    ("shipments", "consignee", "TEXT NOT NULL DEFAULT ''"),
    ("shipments", "notify", "TEXT NOT NULL DEFAULT ''"),
    ("shipments", "incoterm", "VARCHAR(20) NOT NULL DEFAULT ''"),
    ("shipments", "invoice_no", "VARCHAR(40) NOT NULL DEFAULT ''"),
    ("products", "cheaper", "VARCHAR(240) NOT NULL DEFAULT ''"),
    ("products", "cheaper_price", "FLOAT NOT NULL DEFAULT 0"),  # the budget price per unit for the cheaper option (CNY; 0 = none)  # look for a cheaper option of this product (the note; '' = not)  # the order's version the changes are counted from (ordering.set_baseline)
    ("projects", "show_currency", "VARCHAR(3) NOT NULL DEFAULT 'CNY'"),  # the designer's pages: amounts in USD or CNY
    ("projects", "features_off", "VARCHAR(60) NOT NULL DEFAULT ''"),  # parts of the app the project does not use: plan, delivery
    ("quotes", "option_label", "VARCHAR(60) NOT NULL DEFAULT ''"),          # one of the options to choose from ('' = a plain quote)
    ("items", "draft", "BOOLEAN NOT NULL DEFAULT FALSE"),           # quick-capture drafts
    ("rooms", "kind", "VARCHAR(10) NOT NULL DEFAULT 'room'"),       # room | area
    ("project_images", "layer", "VARCHAR(20) NOT NULL DEFAULT 'main'"),  # what a floor plan shows (a plan_layers key, layers.py)
    ("item_photos", "thumb_key", "VARCHAR(255) NOT NULL DEFAULT ''"),  # the small copy of a photo ('' = not made yet, '-' = cannot be made)
    ("plan_layers", "kind", "VARCHAR(10) NOT NULL DEFAULT 'plan'"),  # a plan of the floor | a reference sheet (layers.KINDS)
    ("item_photos", "source", "VARCHAR(40) NOT NULL DEFAULT ''"),  # 'sheet:<image id>' for a drawing cut out of a reference sheet
    ("mood_tags", "is_cover", "BOOLEAN NOT NULL DEFAULT FALSE"),  # the inspiration picture starred as its room's cover
    ("item_photos", "digest", "VARCHAR(40) NOT NULL DEFAULT ''"),  # the fingerprint of a photo ('' = not computed yet)
    ("items", "purchase_id", "INTEGER"),  # the purchase that supplies the room line (buying.py); NULL = no supplier chosen yet
    ("projects", "orders_made", "INTEGER NOT NULL DEFAULT 0"),  # the last order number given, so a deleted order's number is not reused
    ("projects", "deposit_pct", "FLOAT NOT NULL DEFAULT 30"),  # the project's lists and defaults (lists.py)
    ("projects", "soon_days", "INTEGER NOT NULL DEFAULT 7"),
    ("projects", "balance_days", "INTEGER NOT NULL DEFAULT 14"),
    ("projects", "lcl_up_to", "FLOAT NOT NULL DEFAULT 12"),
    ("projects", "shipments_made", "INTEGER NOT NULL DEFAULT 0"),  # the last shipment number given (never reused)
    ("cartons", "warehouse_on", "DATE"),  # the day a box arrived at the consolidation warehouse
    ("cartons", "shipment_id", "INTEGER"),  # the shipment (container) a box travels in
    ("purchases", "order_id", "INTEGER"),  # the order a purchase is on (ordering.py); NULL = not ordered yet
    ("payments", "order_id", "INTEGER"),  # the order a payment pays; NULL = paid to the supplier in general
    ("settings", "warehouse_name", "VARCHAR(160) NOT NULL DEFAULT ''"),  # the consolidation warehouse the shops deliver to
    ("settings", "warehouse_address", "TEXT NOT NULL DEFAULT ''"),
    ("settings", "warehouse_contact", "VARCHAR(160) NOT NULL DEFAULT ''"),
    ("quotations", "replaces_id", "INTEGER"),                      # a revised sheet: the earlier document it corrected
    ("items", "product_id", "INTEGER"),                             # the product the room line is one room of (products.id)
    ("products", "name", "VARCHAR(200) NOT NULL DEFAULT ''"),       # the product's own details, one for all its rooms
    ("products", "size", "VARCHAR(160) NOT NULL DEFAULT ''"),
    ("products", "finish", "VARCHAR(160) NOT NULL DEFAULT ''"),
    ("products", "spec", "TEXT NOT NULL DEFAULT ''"),
    ("products", "brand", "VARCHAR(120) NOT NULL DEFAULT ''"),
    ("products", "category", "VARCHAR(60) NOT NULL DEFAULT ''"),
    ("products", "unit", "VARCHAR(10) NOT NULL DEFAULT ''"),
]

# Data fixes for rows written by an older version. Each must be idempotent (safe to run at every start, by several instances):
# the main plan of a floor used to be stored as "furniture"; that key now belongs to no layer (the furniture layout is
# "furnishing"), so relabelling it matches nothing new.
# VARCHAR columns that became TEXT: widened on Postgres by migrate() (SQLite does not enforce a length)
TEXT_COLUMNS = [("cartons", "item_codes"), ("cartons", "contents")]

DATA_MIGRATIONS = [
    ("project_images", "layer", "UPDATE project_images SET layer = 'main' WHERE layer = 'furniture'"),
]


def migrate(eng=None) -> list[str]:
    """Add the columns in COLUMN_MIGRATIONS that the database does not have yet, then apply DATA_MIGRATIONS.
    Returns what was added or changed."""
    eng = eng or engine
    insp = inspect(eng)
    tables = set(insp.get_table_names())
    added = []
    for table, column, ddl in COLUMN_MIGRATIONS:
        if table not in tables:
            continue
        if column in {c["name"] for c in insp.get_columns(table)}:
            continue
        try:
            with eng.begin() as conn:
                conn.execute(text(f"ALTER TABLE {table} ADD COLUMN {column} {ddl}"))
        except Exception:
            # another instance (autoscale starts several) may have added it a moment ago; only a still-missing column is an error
            if column not in {c["name"] for c in inspect(eng).get_columns(table)}:
                raise
            continue
        added.append(f"{table}.{column}")
    if eng.dialect.name == "postgresql":
        for table, column in TEXT_COLUMNS:
            if table not in tables:
                continue
            col = next((c for c in inspect(eng).get_columns(table) if c["name"] == column), None)
            if col is not None and getattr(col["type"], "length", None):
                with eng.begin() as conn:
                    conn.execute(text(f"ALTER TABLE {table} ALTER COLUMN {column} TYPE TEXT"))
                added.append(f"{table}.{column}: TEXT")
    for table, column, sql in DATA_MIGRATIONS:
        if table not in tables or column not in {c["name"] for c in inspect(eng).get_columns(table)}:
            continue
        with eng.begin() as conn:
            n = conn.execute(text(sql)).rowcount
        if n and n > 0:
            added.append(f"{table}.{column}: {n} rows relabelled")
    return added
