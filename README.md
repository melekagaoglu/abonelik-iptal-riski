# Abonelik İptal Riski Paneli

Bir aboneliğin iptal edilme ihtimalini tahmin eden ve sonuçları bir panelde gösteren veritabanı + makine öğrenmesi projesi.

PostgreSQL'deki abone verisi SQL ile çekilir, model eğitilir, tahminler **tekrar veritabanına yazılır** ve Streamlit paneli bu tabloları okuyup gösterir. Veri hiçbir aşamada CSV üzerinden modele verilmez.

![Panel](docs/panel-1.png)

## Ne işe yarar?

Abonelik hizmetlerinde müşteri kaybı doğrudan gelir kaybıdır. Panel şu soruları cevaplar:

- Hangi aboneler iptal etmeye yakın?
- Bu riskli abonelerin toplam aylık geliri ne kadar?
- İptal riskini en çok hangi özellikler artırıyor?
- Seçtiğim tek bir abone neden riskli görünüyor?

Risk eşiği ve sözleşme türü, kenar çubuğundaki filtrelerle değiştirilebilir.

## Mimari

![Mimari diyagram](docs/mimari-diyagram.png)

| Katman | Teknoloji |
|---|---|
| Veritabanı | PostgreSQL 16 (Docker) |
| Veri işleme ve model | Python, pandas, scikit-learn |
| Veritabanı bağlantısı | SQLAlchemy, psycopg2 |
| Panel | Streamlit, Plotly |

Sistem tek makinede, yerel olarak çalışır. Ayrı bir API veya önbellek katmanı yoktur.

## Veritabanı tasarımı

| Tablo | İçerik |
|---|---|
| `subscribers` | Ham abone verisi (7043 satır). `contract` ve `churn` alanlarında indeks var. |
| `predictions` | Her abone için iptal olasılığı, tahmin edilen sınıf ve verinin eğitim/test ayrımı |
| `model_metrics` | Her modelin accuracy, precision, recall ve F1 değerleri |
| `feature_importance` | Modelin her özelliğe verdiği ağırlık |

Ayrıca performans karşılaştırması için aynı veri `customers`, `services` ve `billing` tablolarına bölünmüştür.

## Sonuçlar

Veri seti %80 eğitim (5634 satır), %20 test (1409 satır) olarak ayrılmıştır. Aşağıdaki metrikler test verisi üzerindendir.

| Model | Accuracy | Precision | Recall | F1 |
|---|---|---|---|---|
| **Logistic Regression** | 0,806 | 0,656 | 0,567 | 0,608 |
| Random Forest | 0,786 | 0,621 | 0,503 | 0,555 |

Logistic Regression dört metrikte de daha iyi çıktığı için panelde bu model kullanılır.

Veride aylık sözleşmesi olan abonelerin %42,7'si iptal etmiş, iki yıllık sözleşmelilerin ise yalnızca %2,8'i. Model bu farkı kendi başına öğrenmiştir.

Risk eşiği 0,70 olduğunda 509 abone riskli görünür ve bunların aylık geliri yaklaşık 43.000 dolardır.

### Veri yapısının sorgu süresine etkisi

Tek geniş tablo ile üç tabloya bölünmüş yapı, 20 çalıştırmanın medyanı ile karşılaştırılmıştır.

| Sorgu | Tek tablo | 3 tablo (JOIN) |
|---|---|---|
| Tüm veriyi çekme (model eğitimi) | 12,5 ms | 14,3 ms |
| Filtreli sayım (aylık sözleşme ve iptal) | 0,7 ms | 0,6 ms |

Model eğitimi tüm sütunlara ihtiyaç duyduğu için JOIN küçük bir ek maliyet getirir. Bu veri boyutunda (7043 satır) fark milisaniye düzeyindedir, büyük verilerde sonuç değişebilir.

## Çalıştırma

Gereksinimler: Docker Desktop, Python 3.9+.

```bash
# 1. Veritabanını başlat
docker compose up -d

# 2. Python ortamını kur
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 3. Veri setini indir (Kaggle: "Telco Customer Churn", BlastChar)
#    CSV dosyasını data/veri.csv olarak kaydet

# 4. Veriyi veritabanına yükle
python src/yukle.py

# 5. Modeli eğit ve tahminleri veritabanına yaz
python src/egit.py

# 6. Paneli aç (http://localhost:8501)
streamlit run src/app.py
```

Performans karşılaştırması için: `python src/karsilastir.py`

## Proje yapısı

```
.
├── docker-compose.yml
├── requirements.txt
├── data/            # veri seti (git'e eklenmez)
├── docs/            # ekran görüntüleri ve mimari diyagram
└── src/
    ├── yukle.py         # CSV'yi PostgreSQL'e aktarır
    ├── egit.py          # veriyi SQL ile çeker, modeli eğitir, sonuçları yazar
    ├── karsilastir.py   # tek tablo ve bölünmüş tablo sorgu süresi
    └── app.py           # Streamlit paneli
```

## Veri seti ve sınırlılıklar

- Veri seti Kaggle'daki herkese açık **Telco Customer Churn** verisidir. Gerçek bir şirketin üretim verisi değildir.
- Model, veri setinin tek seferlik bir anlık görüntüsü üzerinde eğitilmiştir. Zamana göre değişimi izlemez.
- Recall değeri 0,57 olduğu için iptal edecek abonelerin yaklaşık yarısı kaçırılmaktadır.
- Veritabanı şifresi yalnızca yerel demo içindir. Gerçek kullanımda ortam değişkenlerinden okunmalıdır.

## Geliştirme fikirleri

- Sınıf dengesizliği için ağırlıklandırma veya eşik ayarı ile recall'u artırmak
- Modeli düzenli olarak yeniden eğiten zamanlanmış bir iş eklemek
- Riskli abonelere öneri veya kampanya bildirimi önermek
- Şifreleri `.env` dosyasından okumak

## Yazar

Melek Ağaoğlu
