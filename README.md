# Hangi yolcular uçuş deneyimlerinden memnun kalır?
Veri Madenciliği (FET445) • Güz 2026 • Ekip: superikili

| Üye | Öğrenci no | Öznitelik seçim yolu | Defter |
|---|---|---|---|
| Uğur Kaynar | 23040301136 | ANOVA F, 40 gösterge | `UgurKaynar_23040301136_superikili_FET445_1.ipynb` |
| Firudin Mustafayev | 22040301139 | Extra Trees önemi, 50 gösterge | `FirudinMustafayev_22040301139_superikili_FET445_2.ipynb` |

Uçuş sonrası anketten yolcunun genel memnuniyet yanıtını (satisfied / neutral or dissatisfied) sınıflandırıyoruz. Birincil ölçüt makro F1. En iyi model 96 göstergeyi kullanan Extra Trees: testte makro F1 0,9612, duyarlılık 0,9421.

Depo: https://github.com/FirudinMustafa/VeriMadenciligi

Sunum videosu: https://www.youtube.com/watch?v=8iXeUHIAUcM

## Veri
Airline Passenger Satisfaction, TJ Klein, Kaggle: https://www.kaggle.com/datasets/teejmahal20/airline-passenger-satisfaction

Lisans alanı "Other (specified in description)" olduğu için ham veri pakete eklenmedi. `indir.py` dosyaları `data/train.csv` ve `data/test.csv` olarak indirir. Kaggle giriş isterse arşivi sayfadan indirip proje klasörüne `archive.zip` adıyla koyun ve `indir.py` betiğini yeniden çalıştırın.

## Çalıştırma sırası (Python 3.12, Windows)
1. `Kur.cmd`: sanal ortamı kurar, `requirements.txt` paketlerini yükler, veriyi indirir.
2. `Calistir.cmd`: `deney.py` betiğini çalıştırır. Keşif, üç yolun karşılaştırması, tek test oturumu ve rapor üretilir (yaklaşık 5 dakika).
3. 1 numaralı defter, ardından 2 numaralı defter (`.venv` çekirdeğiyle, baştan sona). Her defter kendi modellerini yeniden eğitir ve sonucun ekip tablosuyla aynı olduğunu denetler.

Diğer işletim sistemlerinde:

```
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python indir.py
python deney.py
```

`rapor.py` raporu kayıtlı sonuçlardan yeniden oluşturur ve Word dosyasında elle yapılan değişikliklerin üzerine yazar.

## Dosyalar
| Dosya | İçerik |
|---|---|
| `deney.py` | Ortak hazırlık, öznitelik seçimi, modeller, son test |
| `rapor.py` | Raporu Word şablonundan üretir |
| `sonuclar/sozluk.csv` | Veri sözlüğü |
| `sonuclar/katlar.npz` | 5 katın doğrulama indeksleri (tohum 445) |
| `sonuclar/ekip.csv` | Ekip karşılaştırması. `ss` standart sapma, `T` ön eki test, `egitim` eğitim makro F1, `sn` eğitim süresi |
| `sonuclar/*_arama.csv` | Denenen ayarların kat kat puanları |
| `sonuclar/*_secim.txt` | Seçilen göstergeler |
| `sonuclar/gruplar.csv`, `hatalar.csv`, `onem.csv`, `matris.csv` | Seçilen modelin test analizi |

`ekip.csv` içinde boş test hücresi, modelin kendi yolunun finalisti olmadığını gösterir. Test kümesini sadece en iyi modeller için bir kez kullandık.
