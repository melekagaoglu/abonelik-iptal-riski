import time, statistics
from sqlalchemy import create_engine, text

engine = create_engine("postgresql+psycopg2://abonelik:abonelik123@localhost:5432/abonelikdb")

with engine.begin() as conn:
    for t in ["billing", "services", "customers"]:
        conn.execute(text(f"DROP TABLE IF EXISTS {t}"))
    conn.execute(text("""CREATE TABLE customers (
        customer_id TEXT PRIMARY KEY, gender TEXT, senior_citizen SMALLINT,
        partner TEXT, dependents TEXT, tenure INTEGER)"""))
    conn.execute(text("""CREATE TABLE services (
        customer_id TEXT PRIMARY KEY REFERENCES customers(customer_id),
        phone_service TEXT, multiple_lines TEXT, internet_service TEXT,
        online_security TEXT, online_backup TEXT, device_protection TEXT,
        tech_support TEXT, streaming_tv TEXT, streaming_movies TEXT)"""))
    conn.execute(text("""CREATE TABLE billing (
        customer_id TEXT PRIMARY KEY REFERENCES customers(customer_id),
        contract TEXT, paperless_billing TEXT, payment_method TEXT,
        monthly_charges NUMERIC(8,2), total_charges NUMERIC(10,2), churn TEXT)"""))
    conn.execute(text("""INSERT INTO customers
        SELECT customer_id, gender, senior_citizen, partner, dependents, tenure FROM subscribers"""))
    conn.execute(text("""INSERT INTO services
        SELECT customer_id, phone_service, multiple_lines, internet_service, online_security,
               online_backup, device_protection, tech_support, streaming_tv, streaming_movies
        FROM subscribers"""))
    conn.execute(text("""INSERT INTO billing
        SELECT customer_id, contract, paperless_billing, payment_method,
               monthly_charges, total_charges, churn FROM subscribers"""))
    conn.execute(text("CREATE INDEX idx_billing_contract ON billing(contract)"))
    conn.execute(text("CREATE INDEX idx_billing_churn ON billing(churn)"))
    conn.execute(text("ANALYZE"))

def olc(sql, n=20):
    sureler = []
    for _ in range(n):
        t0 = time.perf_counter()
        with engine.connect() as conn:
            conn.execute(text(sql)).fetchall()
        sureler.append((time.perf_counter() - t0) * 1000)
    return statistics.median(sureler)

testler = [
    ("Tüm veriyi çek (model eğitimi için)",
     "SELECT * FROM subscribers",
     "SELECT * FROM customers JOIN services USING (customer_id) JOIN billing USING (customer_id)"),
    ("Filtreli sayım: aylık sözleşme ve iptal",
     "SELECT COUNT(*) FROM subscribers WHERE contract = 'Month-to-month' AND churn = 'Yes'",
     "SELECT COUNT(*) FROM billing WHERE contract = 'Month-to-month' AND churn = 'Yes'"),
]
print("%-42s %14s %14s" % ("Sorgu", "Tek tablo (ms)", "3 tablo (ms)"))
for ad, tek, uc in testler:
    print("%-42s %14.1f %14.1f" % (ad, olc(tek), olc(uc)))
