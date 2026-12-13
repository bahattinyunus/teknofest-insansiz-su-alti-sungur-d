# 🔱 SUNGUR D: Otonom İnsansız Su Altı Aracı (AUV) — TEKNOFEST 2027 İleri Kategori

<p align="center">
  <img src="https://img.shields.io/badge/Vehicle-SUNGUR_D-00ffcc?style=for-the-badge&logo=target" />
  <img src="https://img.shields.io/badge/Platform-Python_3.11-blue?style=for-the-badge&logo=python" />
  <img src="https://img.shields.io/badge/Compute-T3_Gemstone_O1_%7C_Jetson_Orin-orange?style=for-the-badge" />
  <img src="https://img.shields.io/badge/Mission-TEKNOFEST_2027_%C4%B0leri_Kategori-yellow?style=for-the-badge" />
</p>

<p align="center">
  <img src="docs/images/banner.png" alt="SUNGUR D AUV Banner" width="100%">
  <br>
  <i>"SUNGUR D — Bilinmeyeni Keşfet, Derinliklerde Tam Otonom Üstünlük."</i>
</p>

---

## 🎯 TEKNOFEST 2027 Görev Konsepti: Bilinmeyeni Keşfet – Otonom Keşif ve Tespit

**SUNGUR D**, TEKNOFEST 2027 İnsansız Su Altı Sistemleri Yarışması **İleri Kategori** için deniz/kıyı koşullarına uygun olarak geliştirilen tam otonom su altı aracıdır.

### 🌊 Yarışma Formatı ve Parkur Kuralları
- **Ortam & Lig Yapısı:** Deniz/kıyı ortamında **3 grup maçı** + en yüksek puanlı **ilk 8 takım eleme turu**.
- **Süre Yönetimi:** **180 saniye (3 dk)** hazırlık süresi + **600 saniye (10 dk)** tam otonom görev süresi.
- **Parkur Alanı:** 30 m × 30 m sınırlar içinde, 1 m ayırıcı güvenlik payı (`separator_margin_m: 1.0`).
- **Görev Kareleri & Bitiş:** Verilen ziyaret sırasına göre (`Kare 1` → `Kare 2`, her biri 4 m × 4 m) hedef karelerin su altından otonom keşfi ve tespiti, ardından **4 m yarıçaplı bitiş noktasına** (`finish_point`) dönüş ve yüzeye çıkış.
- **Tam Otonomi & Tether Kuralı:** En az **50 m** uzunluğundaki tether yalnızca **tek yönlü telemetri ve acil durum izleme (`telemetry_only`)** amaçlıdır; görev süresince manuel komut gönderimi kesinlikle yasaktır (`manual_commands_allowed: false`).
- **Araç Üstü GNSS (GPS) Sınırı:** Konum düzeltmesi için su yüzeyine çıkış en fazla **5 kez** ve toplamda en fazla **60 saniye** ile sınırlandırılmıştır.

---

## 🧠 Temel Otonomi Yetenekleri

- **Oto İrtifa (Auto Altitude):** BlueRobotics Ping2 Altimeter / DVL + Bar30 basınç sensörü verilerinin Kalman filtresiyle füzyonu ve PID tabanlı deniz tabanından sabit irtifa (`1.5 m`) tutma.
- **Oto Kerteriz (Auto Heading):** BNO055 IMU/Manyetometre füzyonu ile akıntı ve dalga bozucularına karşı hassas yönelim kontrolü.
- **Yerli İşlem Platformu Desteği (T3 Gemstone O1):** Otonomi yazılımı, yerli **T3 Gemstone O1** kartı ve **NVIDIA Jetson Orin Nano** üzerinde çalışacak şekilde hafif, modüler ve donanım-bağımsız tasarlanmıştır.
- **Madde 7.2.3 Uyumlu Web / Leaflet Yer Kontrol İstasyonu (GCS):** Canlı harita üzerinde aracın gerçek zamanlı konumu, izi, parkur sınırları, 4×4 m görev kareleri, 4 m bitiş dairesi, GNSS yüzey sayacı, oto irtifa/kerteriz durumu ve telemetri metrikleri tek yönlü (salt okunur) olarak görselleştirilir.

---

## ⚙️ Donanım Mimarisi (SUNGUR D)

| Bileşen | Donanım / Değer | Şartname Uyumu |
| :--- | :--- | :--- |
| **Gövde & Ağırlık** | 120 cm maks. boyut, 14.5 kg ağırlık | ≤ 25 kg, 20 m derinlik dayanımı |
| **Güç Sistemi** | Araç içi 4S LiPo 10000 mAh (16.8 VDC maks.) | ≤ 50 VDC, sıfır hidrolik |
| **Acil Durdurma (E-Stop)** | Araç gövdesinde manyetik-mekanik kesici | Harici erişilebilir acil kesme |
| **Tether** | ≥ 50 m fiber/bakır telemetri kablosu | Yalnızca telemetri (`telemetry_only`) |
| **Otonomi Bilgisayarı** | T3 Gemstone O1 / NVIDIA Jetson Orin Nano | Yerli donanım teşviki uyumlu |
| **Kontrol Kartı** | STM32 / Pixhawk 6C | 6-DOF düşük seviye kontrol |
| **İtki Sistemi** | 6× BlueRobotics T200 (6 eksenli vektörel) | Tam manevra kabiliyeti |
| **Sensörler** | BNO055 IMU, Ping2 Altimeter / DVL, Bar30 MS5837-30BA, u-blox M10 GNSS | Oto İrtifa, Oto Kerteriz, GNSS sınırı |
| **Kamera & Aydınlatma** | Alt: Sony IMX219 1080p, Ön: USB HD Kamera, 2× BlueRobotics Lumen | Su altı keşif ve tespit |

```mermaid
graph LR
    A["T3 Gemstone O1 / Jetson Orin Nano"] --- B["STM32 / Pixhawk 6C"]
    A --- C["Alt Kamera (IMX219) & On Kamera (USB HD)"]
    A -.->|"Telemetry Only (>=50m Tether)"| G["Madde 7.2.3 Web/Leaflet GCS"]
    B --- D["6x BlueRobotics T200"]
    B --- E["BNO055 / Bar30 / Ping2 DVL / u-blox M10 GNSS"]
    B --- F["2x BlueRobotics Lumen & Manyetik E-Stop"]
```

---

## 🛰️ Madde 7.2.3 Web / Leaflet GCS Arayüzü

<p align="center">
  <img src="docs/images/gcs_mockup.png" alt="SUNGUR D GCS Interface" width="95%">
</p>

- **Harita Katmanı:** Leaflet tabanlı canlı konum takibi, parkur sınırları (30×30 m), `Kare 1` ve `Kare 2` hedefleri ile bitiş dairesi.
- **Güvenlik & Uyum:** Yalnızca telemetri akışı dinlenir; manuel sürüş/komut gönderimi kapalıdır.

---

## 📅 TEKNOFEST 2027 Yarışma Takvimi ve Prestij Ödülleri

### Yarışma Süreci (2027 Takvimi)
| Aşama | Açıklama |
| :--- | :--- |
| **1. Takım Başvurusu** | SUNGUR D takımı ile İleri Kategori başvurusu |
| **2. Ön Tasarım Raporu (ÖTR)** | Sistem mimarisi, mekanik, elektronik ve otonomi konsepti |
| **3. Kritik Tasarım Raporu (KTR)** | Detaylı mühendislik hesapları, sızdırmazlık ve yazılım doğrulaması |
| **4. Araç İnceleme ve Yüzme Videosu (AİYV)** | Oto İrtifa, Oto Kerteriz ve emniyet testlerinin video doğrulaması |
| **5. Final Yarışması (Deniz/Kıyı)** | 3 grup maçı + ilk 8 takım eleme turları |

### Prestij Ödülleri Hedefleri
- **En Özgün Yazılım Ödülü:** Modüler FSM, Kalman sensör füzyonu, Oto İrtifa/Kerteriz ve Madde 7.2.3 Web/Leaflet GCS mimarisi.
- **En Özgün Tasarım Ödülü:** 14.5 kg hafif, 20 m derinlik dayanımlı, sıfır hidrolikli hidrodinamik şasi.
- **Yerli Donanım / T3 Gemstone O1 Kullanımı:** Yerli işlem platformu entegrasyonu ile ek teknik yetkinlik.
- **En İyi Takım Ruhu:** Açık kaynaklı test, dokümantasyon ve CI/CD mühendislik disiplini.

---

## 📂 Proje Mimarisi

```bash
teknofest-insansiz-su-alti/
├── config/
│   ├── hardware_specs.yaml   # SUNGUR D 2027 donanım teknik özellikleri
│   └── mission_profile.yaml  # 2027 İleri Kategori parkur ve görev profili
├── docs/
│   ├── SPEC_COMPLIANCE.md    # TEKNOFEST 2027 Şartname Uyum Raporu
│   ├── architecture.md       # SUNGUR D yazılım ve kontrol mimarisi
│   ├── MATH_MODELS.md        # PID, Bezier ve Kalman denklemleri
│   └── images/               # Görseller ve GCS diyagramları
├── src/
│   ├── main.py               # Merkezi otonomi döngüsü (SungurDAUV)
│   ├── dashboard.py          # Madde 7.2.3 Web/Leaflet GCS sunucusu
│   ├── sim_runner.py         # 6-DOF SIL görev simülatörü ve doğrulama aracı
│   └── modules/              # Navigation, MissionPlanner, Vision, Sonar, Failsafe, Drivers...
├── tests/                    # Pytest birim ve entegrasyon testleri
├── requirements.txt          # Minimal Python bağımlılıkları
└── Makefile                  # Çapraz platform test, lint ve temizlik komutları
```

---

## 🚀 Hızlı Başlangıç

```bash
# Repoyu klonla
git clone https://github.com/bahattinyunus/teknofest-insansiz-su-alti
cd teknofest-insansiz-su-alti

# Bağımlılıkları yükle
pip install -r requirements.txt

# Testleri ve kod standartlarını çalıştır
pytest -v tests/
flake8 src tests --max-line-length=120

# SUNGUR D otonom görevini veya GCS arayüzünü başlat
python src/main.py
python src/dashboard.py
```

---

## 🛠️ Teknik Dokümantasyon
- 📋 **[TEKNOFEST 2027 Şartname Uyum Raporu](docs/SPEC_COMPLIANCE.md)**
- 🏗️ **[Sistem Mimarisi (SUNGUR D)](docs/architecture.md)**
- 📐 **[Matematiksel Modeller](docs/MATH_MODELS.md)** & **[Hidrodinamik & Güç Hesapları](docs/MATHEMATICS.md)**
- 🔧 **[Saha Bakım, 2 dk Sızdırmazlık & 3 dk Ön Kontrol](docs/MAINTENANCE.md)**
- 📄 **[KTR 2027 (≤20 Sayfa) Şablonu](docs/KTR_2027_OUTLINE.md)**
- 🎥 **[Kabiliyet Gösterimi Videosu (≤5 dk) Protokolü](docs/KABILIYET_VIDEO_PROTOCOL_2027.md)**
- 🏆 **[Prestij Ödülleri & Alan Jürisi Paketi](docs/PRESTIJ_ODULLERI_2027.md)**
- 📊 **[Rakip Analizi](docs/COMPETITOR_ANALYSIS.md)**

---

<p align="center">
  <b>SUNGUR D</b> — TEKNOFEST 2027 İnsansız Su Altı Sistemleri Yarışması (İleri Kategori)
</p>

<!-- ARAT-DYNAMICS-BRAND -->
<div align="center">

<a href="https://github.com/ARAT-DYNAMICS">
  <img src="https://img.shields.io/badge/ARAT_DYNAMICS-ENGINEERING%20%26%20OPEN%20SOURCE-0B1F3A?style=for-the-badge" alt="Arat Dynamics" />
</a>

<br/><br/>

<img src="https://img.shields.io/badge/PROJECT%20FOCUS-TEKNOFEST-163A5F?style=for-the-badge" alt="Project focus: TEKNOFEST" />
<img src="https://img.shields.io/badge/OPEN%20SOURCE-ARAT%20DYNAMICS-8B6F47?style=for-the-badge" alt="Open source by Arat Dynamics" />

<br/><br/>

<sub><strong>BUILDING WHAT COMES NEXT</strong></sub><br/>
<sub>Designed &amp; engineered by</sub><br/>
<a href="https://github.com/ARAT-DYNAMICS"><strong>Arat Dynamics</strong></a>
&nbsp;&middot;&nbsp;
<strong>Bahattin Yunus ÇETİN</strong>

</div>
<!-- /ARAT-DYNAMICS-BRAND -->
