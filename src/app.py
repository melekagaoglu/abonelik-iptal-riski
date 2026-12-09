import pandas as pd
import plotly.express as px
import streamlit as st
from decimal import Decimal
from sqlalchemy import create_engine, text

engine = create_engine("postgresql+psycopg2://abonelik:abonelik123@localhost:5432/abonelikdb")
RENK = "#B76E79"

def sorgu(sql, params=None):
    with engine.connect() as conn:
        df = pd.read_sql(text(sql), conn, params=params)
    for c in df.columns:
        if df[c].dtype == object and len(df) and isinstance(df[c].iloc[0], Decimal):
            df[c] = df[c].astype(float)
    return df

st.set_page_config(page_title="Abonelik İptal Riski", page_icon="📉", layout="wide")
st.title("Abonelik İptal Riski Paneli")
st.caption("Makine öğrenmesi modeli, hangi abonelerin iptal etme ihtimalinin yüksek olduğunu tahmin eder. "
           "Veri PostgreSQL'den okunur, tahminler veritabanına geri yazılır.")

# Kenar çubuğu
sozlesmeler = sorgu("SELECT DISTINCT contract FROM subscribers ORDER BY contract")["contract"].tolist()
secim = st.sidebar.selectbox("Sözleşme türü", ["Tümü"] + sozlesmeler)
esik = st.sidebar.slider("Risk eşiği (iptal olasılığı)", 0.0, 1.0, 0.7, 0.05)
st.sidebar.markdown("---")
st.sidebar.caption("Veri seti: Kaggle, Telco Customer Churn (7043 abone)")

riskli = sorgu("""
    SELECT s.customer_id, s.contract, s.tenure, s.monthly_charges, p.churn_probability
    FROM predictions p JOIN subscribers s USING (customer_id)
    WHERE p.churn_probability >= :esik
      AND (:secim = 'Tümü' OR s.contract = :secim)
    ORDER BY p.churn_probability DESC
""", {"esik": esik, "secim": secim})
toplam = int(sorgu("SELECT COUNT(*) AS n FROM subscribers").iloc[0]["n"])
metrik = sorgu("SELECT * FROM model_metrics ORDER BY f1_score DESC LIMIT 1").iloc[0]

k1, k2, k3, k4 = st.columns(4)
k1.metric("Toplam abone", toplam)
k2.metric("Riskli abone", len(riskli))
k3.metric("Riskli abonelerin aylık geliri", "%.0f $" % riskli["monthly_charges"].sum())
k4.metric("Model doğruluğu", "%%%.1f" % (metrik["accuracy"] * 100), help=metrik["model_name"])

# Grafikler
g1, g2 = st.columns(2)
with g1:
    st.subheader("İptal olasılığı dağılımı")
    tum = sorgu("SELECT churn_probability FROM predictions")
    fig = px.histogram(tum, x="churn_probability", nbins=20, color_discrete_sequence=[RENK],
                       labels={"churn_probability": "İptal olasılığı", "count": "Abone sayısı"})
    fig.add_vline(x=esik, line_dash="dash", annotation_text="eşik")
    fig.update_layout(yaxis_title="Abone sayısı", margin=dict(t=20))
    st.plotly_chart(fig, use_container_width=True)
with g2:
    st.subheader("Sözleşme türüne göre ortalama risk")
    ort = sorgu("""SELECT s.contract, AVG(p.churn_probability) AS ortalama
                   FROM predictions p JOIN subscribers s USING (customer_id)
                   GROUP BY s.contract ORDER BY ortalama DESC""")
    fig = px.bar(ort, x="contract", y="ortalama", color_discrete_sequence=[RENK],
                 labels={"contract": "Sözleşme", "ortalama": "Ortalama iptal olasılığı"})
    fig.update_layout(margin=dict(t=20))
    st.plotly_chart(fig, use_container_width=True)

st.subheader("İptali en çok ne tetikliyor?")
try:
    fi = sorgu("SELECT feature, importance FROM feature_importance")
    fi["abs"] = fi["importance"].abs()
    top = fi.sort_values("abs", ascending=False).head(10).sort_values("importance")
    top["feature"] = top["feature"].str.replace("_", " ")
    top["Etki"] = (top["importance"] > 0).map({True: "Riski artırır", False: "Riski azaltır"})
    fig = px.bar(top, x="importance", y="feature", orientation="h", color="Etki",
                 color_discrete_map={"Riski artırır": RENK, "Riski azaltır": "#9aa5b1"},
                 labels={"importance": "Modeldeki ağırlık", "feature": ""})
    fig.update_layout(margin=dict(t=20))
    st.plotly_chart(fig, use_container_width=True)
except Exception:
    st.info("Özellik önemleri henüz yok. src/egit.py dosyasını bir kez çalıştırın.")

# Tek abone analizi
st.subheader("Tek abone analizi")
if riskli.empty:
    st.info("Bu eşikte riskli abone yok. Eşiği düşürün.")
else:
    secili = st.selectbox("Abone seç (en riskliden başlayarak)", riskli["customer_id"].head(200).tolist())
    d = sorgu("""SELECT s.*, p.churn_probability FROM subscribers s
                 JOIN predictions p USING (customer_id) WHERE customer_id = :id""", {"id": secili}).iloc[0]
    a, b, c = st.columns(3)
    a.metric("İptal olasılığı", "%%%.0f" % (d["churn_probability"] * 100))
    b.metric("Sözleşme", d["contract"])
    c.metric("Aylık ücret", "%.2f $" % d["monthly_charges"])
    st.write("Abonelik süresi: **%d ay** · İnternet: **%s** · Ödeme: **%s**" % (d["tenure"], d["internet_service"], d["payment_method"]))

st.subheader("En riskli abonelikler")
st.dataframe(riskli.head(50), use_container_width=True)

st.subheader("Model karşılaştırması")
st.dataframe(sorgu("SELECT model_name, accuracy, precision_score, recall_score, f1_score FROM model_metrics"), use_container_width=True)
