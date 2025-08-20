import json
import uuid
from sqlalchemy import create_engine, text

def safe_uuid(val):
    """Return a valid UUID string if possible; otherwise return None."""
    if val is None:
        return None
    try:
        # This will raise an exception if val is not a valid UUID string.
        return str(uuid.UUID(val))
    except Exception:
        return None

# Define your database connection string.
db_url = "postgresql+psycopg://postgres:harsh@localhost:5433/regai_restored"
engine = create_engine(db_url)

# Load your JSON from file.
with open('res.json', 'r',encoding='utf-8') as f:
    data = json.load(f)

# Prepare the insert statement. (Psycopg typically adapts Python lists to PostgreSQL text[].)
insert_sql = text("""
INSERT INTO workbench_definitions (
    definition_id,
    source,
    reference,
    term,
    definition,
    term_references,
    definition_type,
    source_type,
    organization_id,
    user_id
)
VALUES (
    :definition_id,
    :source,
    :reference,
    :term,
    :definition,
    :term_references,
    :definition_type,
    :source_type,
    :organization_id,
    :user_id
)
""")

with engine.connect() as conn:
    with conn.begin():
        for record in data:
            params = {
                "definition_id": safe_uuid(record.get("definition_id")),
                "source": record.get("source"),
                "reference": record.get("reference"),  # assuming JSON list → PostgreSQL text[]
                "term": record.get("term"),
                "definition": record.get("definition"),
                "term_references": record.get("term_references"),
                "definition_type": record.get("definition_type"),
                "source_type": record.get("source_type"),
                # Use safe_uuid to validate organization_id and user_id; invalid ones become NULL.
                "organization_id": safe_uuid(record.get("organization_id")),
                "user_id": safe_uuid(record.get("user_id")),
            }
            conn.execute(insert_sql, params)

print("Data inserted successfully.")
