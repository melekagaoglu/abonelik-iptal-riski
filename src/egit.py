import time
import pandas as pd
from sqlalchemy import create_engine, text
from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score

engine = create_engine("postgresql+psycopg2://abonelik:abonelik123@localhost:5432/abonelikdb")

# 1) Veriyi doğrudan veritabanından SQL ile çek
t0 = time.time()
with engine.connect() as conn:
    df = pd.read_sql(text("SELECT * FROM subscribers"), conn)
sorgu_suresi = time.time() - t0
print("Veritabanından", len(df), "satır çekildi. Süre: %.3f sn" % sorgu_suresi)

# 2) Ön işleme
sayisal = ["tenure", "monthly_charges", "total_charges"]
for kolon in sayisal:
    df[kolon] = df[kolon].astype(float)
df["total_charges"] = df["total_charges"].fillna(0)   # yeni müşterilerde boş, 0 yapıldı

y = (df["churn"] == "Yes").astype(int)
X = df.drop(columns=["customer_id", "churn"])
kategorik = [k for k in X.columns if k not in sayisal]

onisleme = ColumnTransformer([
    ("sayi", StandardScaler(), sayisal),                           # normalizasyon
    ("kat", OneHotEncoder(handle_unknown="ignore"), kategorik),    # kategorik -> sayı
])

# 3) Eğitim / test ayrımı (%80 / %20)
X_egitim, X_test, y_egitim, y_test, idx_egitim, idx_test = train_test_split(
    X, y, df.index, test_size=0.2, random_state=42, stratify=y
)

# 4) İki algoritmayı eğit ve test et
modeller = {
    "Logistic Regression": LogisticRegression(max_iter=1000),
    "Random Forest": RandomForestClassifier(n_estimators=200, random_state=42),
}
sonuclar = []
egitilen = {}
for ad, model in modeller.items():
    boru = Pipeline([("on", onisleme), ("model", model)])
    boru.fit(X_egitim, y_egitim)
    tahmin = boru.predict(X_test)
    sonuclar.append({
        "model_name": ad,
        "accuracy": accuracy_score(y_test, tahmin),
        "precision_score": precision_score(y_test, tahmin),
        "recall_score": recall_score(y_test, tahmin),
        "f1_score": f1_score(y_test, tahmin),
    })
    egitilen[ad] = boru

metrikler = pd.DataFrame(sonuclar).round(4)
print("\nTest sonuçları:")
print(metrikler.to_string(index=False))

en_iyi_ad = metrikler.sort_values("f1_score", ascending=False).iloc[0]["model_name"]
en_iyi = egitilen[en_iyi_ad]
print("\nEn iyi model (F1'e göre):", en_iyi_ad)

# 5) Sonuçları veritabanına geri yaz
olasilik = en_iyi.predict_proba(X)[:, 1]
ayrim = pd.Series("egitim", index=df.index)
ayrim.loc[idx_test] = "test"
tahminler = pd.DataFrame({
    "customer_id": df["customer_id"],
    "churn_probability": olasilik.round(4),
    "predicted_churn": en_iyi.predict(X),
    "model_name": en_iyi_ad,
    "data_split": ayrim,
})

with engine.begin() as conn:
    conn.execute(text("DROP TABLE IF EXISTS predictions"))
    conn.execute(text("DROP TABLE IF EXISTS model_metrics"))
    conn.execute(text("""
        CREATE TABLE predictions (
            customer_id       TEXT PRIMARY KEY REFERENCES subscribers(customer_id),
            churn_probability NUMERIC(5,4),
            predicted_churn   SMALLINT,
            model_name        TEXT,
            data_split        TEXT,
            created_at        TIMESTAMP DEFAULT NOW()
        )
    """))
    conn.execute(text("""
        CREATE TABLE model_metrics (
            id              SERIAL PRIMARY KEY,
            model_name      TEXT,
            accuracy        NUMERIC(5,4),
            precision_score NUMERIC(5,4),
            recall_score    NUMERIC(5,4),
            f1_score        NUMERIC(5,4),
            created_at      TIMESTAMP DEFAULT NOW()
        )
    """))
tahminler.to_sql("predictions", engine, if_exists="append", index=False)
metrikler.to_sql("model_metrics", engine, if_exists="append", index=False)

# 6) Geri yazılanı SQL ile oku ve göster
with engine.connect() as conn:
    risk = pd.read_sql(text("""
        SELECT s.customer_id, s.contract, s.monthly_charges, p.churn_probability
        FROM predictions p JOIN subscribers s USING (customer_id)
        WHERE p.data_split = 'test'
        ORDER BY p.churn_probability DESC LIMIT 5
    """), conn)
print("\nİptal riski en yüksek 5 abonelik (test verisi):")
print(risk.to_string(index=False))

# 7) Hangi özellik iptal riskini ne kadar etkiliyor? (veritabanına kaydet)
on = en_iyi.named_steps["on"]
m = en_iyi.named_steps["model"]
isimler = on.get_feature_names_out()
deger = m.coef_[0] if hasattr(m, "coef_") else m.feature_importances_
onem = pd.DataFrame({"feature": isimler, "importance": deger.round(4), "model_name": en_iyi_ad})
onem["feature"] = onem["feature"].str.replace("sayi__", "", regex=False).str.replace("kat__", "", regex=False)
onem.to_sql("feature_importance", engine, if_exists="replace", index=False)
print("Özellik önemleri kaydedildi")
