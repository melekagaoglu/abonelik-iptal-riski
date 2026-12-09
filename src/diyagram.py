import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

PINK = "#B76E79"
SOFT = "#f7e8ec"
INK = "#2b2024"
MUT = "#7a6a6f"

fig, ax = plt.subplots(figsize=(14, 7.8))
ax.set_xlim(0, 100)
ax.set_ylim(0, 56)
ax.axis("off")

def kutu(x, y, w, h, metin, bold=False, fill=SOFT):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.2,rounding_size=0.8",
                                fc=fill, ec=PINK, lw=1.6))
    ax.text(x + w / 2, y + h / 2, metin, ha="center", va="center", fontsize=10.5,
            color=INK, fontweight="bold" if bold else "normal")

def ok(noktalar, etiket=None, yer=None):
    for a, b in zip(noktalar[:-2], noktalar[1:-1]):
        ax.plot([a[0], b[0]], [a[1], b[1]], color=INK, lw=1.6)
    a, b = noktalar[-2], noktalar[-1]
    ax.annotate("", xy=b, xytext=a, arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.6))
    if etiket:
        ax.text(yer[0], yer[1], etiket, fontsize=9, color=MUT, ha="center",
                bbox=dict(fc="white", ec="none", pad=1.5))

ax.text(2, 54, "Abonelik İptal Riski: Sistem Mimarisi", fontsize=20, fontweight="bold", color=INK)
ax.text(2, 51.3, "Veritabanı ve makine öğrenmesi arasında iki yönlü veri akışı", fontsize=11, color=MUT)

# Docker bölgesi
ax.add_patch(FancyBboxPatch((30, 8), 37, 38, boxstyle="round,pad=0.2,rounding_size=1.2",
                            fc="#fcf5f7", ec=MUT, lw=1.4, ls="--"))
ax.text(31.5, 9.6, "Docker konteyneri: PostgreSQL 16", fontsize=10, fontweight="bold", color=MUT)

kutu(32, 34, 33, 8, "subscribers\nham veri, 7043 satır")
kutu(32, 13, 33, 11, "predictions\nmodel_metrics\nfeature_importance\n(modelin yazdığı çıktılar)")
kutu(3, 36, 21, 9, "Kaggle:\nTelco Customer Churn (CSV)", fill="#fbf0f3")
kutu(3, 15, 21, 18, "Python\n(pandas, scikit-learn)\nön işleme,\nLogistic Regression,\nRandom Forest,\ndeğerlendirme")
kutu(74, 13, 22, 11, "Streamlit paneli\n(Plotly grafikleri)", bold=True)
kutu(74, 34, 22, 7, "Kullanıcı (tarayıcı)", fill="#fbf0f3")

ok([(24, 40.5), (32, 39)], "yukle.py (tek seferlik)", (28, 44))
ok([(32, 38), (27, 38), (27, 29), (24, 29)], "SELECT (SQL)", (27, 33.5))
ok([(24, 20), (27, 20), (27, 17), (32, 17)], "tahminleri yaz", (27, 22))
ok([(65, 18.5), (74, 18.5)], "SELECT (SQL)", (69.5, 21))
ok([(85, 24), (85, 34)], "HTTP localhost:8501", (85, 29))

ax.text(2, 5, "Tek makine, yerel kurulum. PostgreSQL bağlantısı: TCP 5432 (SQLAlchemy, psycopg2). Panel: HTTP 8501.",
        fontsize=10, color=INK)
ax.text(2, 2.5, "Önbellek katmanı ve ayrı bir API yoktur. Panel ve model veritabanına doğrudan bağlanır.",
        fontsize=10, color=INK)

fig.savefig("docs/mimari-diyagram.png", dpi=150, bbox_inches="tight", facecolor="white")
print("docs/mimari-diyagram.png oluşturuldu")
