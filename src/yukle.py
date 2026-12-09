import pandas as pd
from sqlalchemy import create_engine, text

engine = create_engine("postgresql+psycopg2://abonelik:abonelik123@localhost:5432/abonelikdb")

df = pd.read_csv("data/veri.csv")
df.columns = [
    "customer_id", "gender", "senior_citizen", "partner", "dependents",
    "tenure", "phone_service", "multiple_lines", "internet_service",
    "online_security", "online_backup", "device_protection", "tech_support",
    "streaming_tv", "streaming_movies", "contract", "paperless_billing",
    "payment_method", "monthly_charges", "total_charges", "churn",
]
# total_charges bazı satırlarda boş metin, sayıya çevir (boşlar NULL olur)
df["total_charges"] = pd.to_numeric(df["total_charges"], errors="coerce")

with engine.begin() as conn:
    conn.execute(text("DROP TABLE IF EXISTS subscribers"))
    conn.execute(text("""
        CREATE TABLE subscribers (
            customer_id       TEXT PRIMARY KEY,
            gender            TEXT,
            senior_citizen    SMALLINT,
            partner           TEXT,
            dependents        TEXT,
            tenure            INTEGER,
            phone_service     TEXT,
            multiple_lines    TEXT,
            internet_service  TEXT,
            online_security   TEXT,
            online_backup     TEXT,
            device_protection TEXT,
            tech_support      TEXT,
            streaming_tv      TEXT,
            streaming_movies  TEXT,
            contract          TEXT,
            paperless_billing TEXT,
            payment_method    TEXT,
            monthly_charges   NUMERIC(8,2),
            total_charges     NUMERIC(10,2),
            churn             TEXT
        )
    """))
    conn.execute(text("CREATE INDEX idx_subscribers_contract ON subscribers(contract)"))
    conn.execute(text("CREATE INDEX idx_subscribers_churn ON subscribers(churn)"))

df.to_sql("subscribers", engine, if_exists="append", index=False)

with engine.connect() as conn:
    n = conn.execute(text("SELECT COUNT(*) FROM subscribers")).scalar()
print(n, "satır yüklendi")
