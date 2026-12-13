<div align="center">

<img src="docs/images/sungur_d_hero_banner.jpg" alt="SUNGUR D Autonomous Underwater Vehicle — TEKNOFEST 2027" width="100%" />

<br/><br/>

# 🔱 SUNGUR D
### Otonom Keşif ve Deniz Tabanı Hedef Tespit İnsansız Su Altı Aracı (AUV)
**TEKNOFEST 2027 İnsansız Su Altı Sistemleri Yarışması — İleri Kategori**  
*“Bilinmeyeni Keşfet – Otonom Keşif ve Tespit”*

<br/>

[![TEKNOFEST 2027](https://img.shields.io/badge/TEKNOFEST_2027-İleri_Kategori-0B1F3A?style=for-the-badge&logo=rocket&logoColor=00E5FF)](docs/SPEC_COMPLIANCE.md)
[![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-163A5F?style=for-the-badge&logo=python&logoColor=white)](requirements.txt)
[![Tests](https://img.shields.io/badge/Pytest-47%2F47_Passing-00A86B?style=for-the-badge&logo=pytest&logoColor=white)](tests/)
[![Lint](https://img.shields.io/badge/Flake8-0_Errors-007ACC?style=for-the-badge&logo=checkmarx&logoColor=white)](.flake8)
[![GCS](https://img.shields.io/badge/Madde_7.2.3-K--K_Yazılımı_Hazır-00B8D4?style=for-the-badge&logo=leaflet&logoColor=white)](src/dashboard.py)
[![Compute](https://img.shields.io/badge/Compute-T3_Gemstone_O1_%7C_Jetson-8B6F47?style=for-the-badge&logo=nvidia&logoColor=white)](config/hardware_specs.yaml)
[![License: MIT](https://img.shields.io/badge/License-MIT-222222?style=for-the-badge)](LICENSE)

<br/>

[🧭 Görev & Puanlama](#-teknofest-2027-ileri-kategori-görev-senaryosu) •
[🏗️ Sistem Mimarisi](#️-sistem-mimarisi-ve-otonomi-akışı) •
[⚙️ Donanım](#️-sungur-d-donanım-ve-fiziksel-şartname-uyumu) •
[🖥️ Komuta Kontrol (K-K)](#️-madde-723-uyumlu-komuta-kontrol-yazılımı-k-k--gcs) •
[👁️ Görüntü İşleme](#️-görüntü-işleme-piksel-dünya-projeksiyonu-ve-takip) •
[🧪 6-DOF SIL Simülatörü](#-6-dof-sil-görev-simülatörü-ve-doğrulama-madde-824) •
[🚀 Kurulum](#-hızlı-başlangıç) •
[📚 Dokümantasyon](#-teknofest-2027-takvimi-prestij-ödülleri-ve-dokümantasyon)

</div>

---

## 🌊 Proje Vizyonu

**SUNGUR D**, açık deniz ve korunaklı koy koşullarında insan müdahalesi olmaksızın deniz tabanı keşfi, otonom seyrüsefer ve gerçek zamanlı su altı hedef tespiti icra etmek üzere tasarlanan **modüler, yerli ve uçtan uca doğrulanmış bir İnsansız Su Altı Aracı (AUV)** ve **Komuta Kontrol (K-K)** ekosistemidir.

Proje; **TEKNOFEST 2027 İnsansız Su Altı Sistemleri Yarışması İleri Kategori** (*Bilinmeyeni Keşfet – Otonom Keşif ve Tespit*) teknik şartnamesinin her bir maddesine tam uyum sağlamak üzere **sıfır simülasyon sızıntısı (anti-simülasyon)**, **tek yönlü telemetri kilidi**, **geofence tabanlı separatör koruması**, **kapalı çevrim Oto İrtifa / Oto Kerteriz kontrolü** ve **çarpışma/güç kesintisine dayanıklı `.jsonl` kara kutu kayıt altyapısı** prensipleriyle mühendislik disiplininde geliştirilmiştir.

> [!IMPORTANT]
> **Anti-Simülasyon ve Donanım Bütünlüğü İlkesi (Madde 7.3.1 & 7.3.2.3)**  
> `SUNGUR D` üretim (`REAL_HARDWARE`) modunda **asla sahte/rastgele sensör veya telemetri verisi üretmez**. Fiziksel sensör bağlantısı olmadığında tüm sürücüler `valid=False` döner ve Komuta Kontrol ekranı açıkça **`BAĞLANTI YOK / VERİ YOK`** durumunu gösterir. Simülasyon ve test koşuları yalnızca açık `--demo-replay` veya `sim_mode=True` bayraklarıyla izole `logs/sim/` klasöründe yürütülür.

---

## 🧭 TEKNOFEST 2027 İleri Kategori Görev Senaryosu

2027 sezonunda İleri Kategori, havuz ortamından **açık deniz / korunaklı koy** ortamına taşınmış ve **Lig Usulü** formata geçmiştir:
- **Müsabaka Formatı:** 3 Lig Maçı + İlk 8 Takım Tek Maç Eleme (Çeyrek Final → Yarı Final → Final / Üçüncülük).
- **Maç Zamanlaması:** **3 dakika (180 sn)** kesintisiz hazırlık + **10 dakika (600 sn)** tam otonom görev süresi (mola yok).
- **Ön Şart:** İlk lig maçından önce hakem heyeti önünde **Komuta Kontrol Yeterlilik Testi (Madde 7.1.4 & 7.2.3)** başarıyla geçilmelidir.
- **Görev Akışı:** Araç, hakemin başlangıçta Komuta Kontrol sistemine girdiği **Varış Noktası (4 m kabul yarıçapı)** ve hakem tarafından basılan **Görevi Başlat** komutuyla tamamen su altından **Kare 1** ve **Kare 2** ($\ge 4\text{ m} \times 4\text{ m}$) alanlarına intikal eder, her iki karede yüzeye çıkar, deniz tabanındaki hedef objeyi kamerasıyla otomatik tespit edip haritada doğru karede işaretler, ardından su altından varış noktasına dönüp yüzeye çıkarak seyir izini dondurur.

### 🏆 220 Puanlık Görev, Süre ve Bonus Matrisi (`ScoreTracker`)

| Puan Kalemi | Kategori | Puan Değeri | Kazanım Koşulu & SUNGUR D Uygulaması |
| :--- | :--- | :---: | :--- |
| **1. Karede Yüzeye Çıkış** | Görev (GP) | **+20** | Su altından intikal + `Kare 1` sınırları içinde yüzeye çıkış (`SquareArea.contains`) |
| **2. Karede Yüzeye Çıkış** | Görev (GP) | **+20** | Su altından intikal + `Kare 2` sınırları içinde yüzeye çıkış |
| **Otomatik CV Obje Tespiti** | Görev (GP) | **+15** | `VisionSystem` + `ObjectTracker` (3 kare doğrulama) + K-K'da donmuş işaretli kare |
| **Doğru Karede Harita İşaretleme** | Görev (GP) | **+15** | Pinhole piksel→dünya projeksiyonu + sınır dahil (`<=`) kare sınıflandırması |
| **Varış Noktasında Yüzeye Çıkış** | Görev (GP) | **+30** | Hakem varış noktasına **$\le 4\text{ m}$** yarıçapta çıkış + `navigation.freeze_trajectory()` |
| **Süre Puanı (SP)** | Performans | **0 – 100** | Yalnızca **GP = 100** tamamlandığında: $\text{SP} = \text{GP} \times \frac{\text{Kalan Süre (sn)}}{600}$ |
| **Kusursuz Seyir Bonusu** | Bonus (BP) | **+10** | Araç üstü GNSS ile Kare 1/2/Varış dışında **0 ekstra çıkış** + GP = 100 |
| **Tespit Kaydı Bonusu** | Bonus (BP) | **+5** | Tespit anı görüntüsünde/K-K ekranında **zaman damgası + tahmini koordinat** |
| **Kare Giriş Bildirimi Bonusu** | Bonus (BP) | **+5** | Her iki kareye girişte **kare adı + giriş zamanı** otomatik K-K bildirimi |
| **TEORİK AZAMİ MAÇ SKORU** | **Toplam** | **220 Puan** | Ligde 3 maç üzerinden azami **660 Puan** |

### 🛡️ Kural İhlali ve Ceza Korumaları

| 2027 Kural İhlali | Ceza / Yaptırım | SUNGUR D Yazılım Koruması |
| :--- | :--- | :--- |
| **Otonomda araca manuel komut/veri gönderimi** | Görev sonlanır; süre puanı silinir | `CommunicationSystem` → `AUTONOMOUS` modda **`TELEMETRY_ONLY_LOCK`** (yalnızca `ABORT`/`CANCEL` izni) |
| **Separatörü geçip rakip sahaya girme** | **-20 puan / geçiş** (temasta **-50 puan**) | `FieldBounds(separator_margin_m=1.0)` ile tüm Bezier ve tarama noktaları güvenli alana kilitlenir |
| **Araç üstü GPS çıkış limiti aşımı (>5 çıkış / >60 sn)** | Parkur baştan başlar (600 sn saat durmaz) | `FailsafeSystem.update_surface_state()` yükselen kenar + kümülatif süre sayacı ve `reset_parkour(keep_timer=True)` |
| **Seyir izi gösterilmemesi** | Tüm görevler geçersiz sayılır | `NavigationSystem` her tick'te zaman damgalı seyir izi üretir ve varışta son noktayı dondurur |
| **Simüle veri kullanımı** | **0 puan / Diskalifiye** + kaynak kod incelemesi | `REAL_HARDWARE` / `SIMULATION` tam ayrımı (`logs/real/` vs `logs/sim/`), varsayılan bağlantısız K-K |

---

## 🏗️ Sistem Mimarisi ve Otonomi Akışı

SUNGUR D yazılım yığını, **araç üzeri otonomi bilgisayarı (Onboard Autonomy Stack)** ile **kıyıdaki Komuta Kontrol İstasyonu (GCS)** arasında **$\ge 50\text{ m}$ tek yönlü telemetri kablosu** ile izole edilmiş katmanlı bir mimari kullanır.

```mermaid
flowchart LR
    subgraph VEHICLE["🔱 SUNGUR D — Araç Üzeri Otonomi (T3 Gemstone O1 / Jetson Orin Nano)"]
        direction TB
        DRV["Donanım Sürücüleri<br/>Ping2 • Bar30 • BNO055 • u-blox M10 • IMX219 • Lumen"]
        KF["dt-Duyarlı Kalman & EKF<br/>kalman_filter.py • navigation.py"]
        VIS["Görüntü İşleme & Takip<br/>vision.py • tracker.py (3-Kare Kilit)"]
        FSM["Non-Blocking 2027 FSM<br/>main.py (SungurDAUV) • mission_planner.py"]
        CTRL["Oto İrtifa & Oto Kerteriz PID<br/>pid_tuner.py • path_planner.py (Geofence)"]
        SAFE["Failsafe, Watchdog & Kara Kutu<br/>failsafe.py • diagnostics.py • logger.py (.jsonl)"]
        ACT["6× BlueRobotics T200 İtki<br/>MAVLink / STM32 / Pixhawk 6C"]

        DRV --> KF
        DRV --> VIS
        KF --> FSM
        VIS --> FSM
        FSM --> CTRL
        CTRL --> ACT
        SAFE -.->|"E-Stop / GPS 5-60s / Geofence"| FSM
    end

    subgraph TETHER["🔌 ≥50 m Kablo — Madde 7.2.2"]
        LOCK["TELEMETRY_ONLY_LOCK<br/>Otonomda Tek Yönlü Telemetri Akışı"]
    end

    subgraph GCS["🖥️ Komuta Kontrol Yazılımı — Madde 7.2.3 (dashboard.py + gcs_web)"]
        MAP["Çevrimdışı Taktik Harita<br/>Kare 1/2 • Seyir İzi • Mesafe Cetveli"]
        TEL["Canlı Telemetri & Bonuslar<br/>İrtifa • Kerteriz • GPS X/5 • Bildirimler"]
        CAM["Canlı Kamera & Donmuş Tespit Karesi<br/>BBox • Zaman • Tahmini Koordinat (+5)"]
    end

    FSM -->|"JSON Telemetri (TX)"| LOCK
    LOCK --> MAP
    LOCK --> TEL
    LOCK --> CAM
    GCS -.->|"Yalnızca PREP: Start/Finish • Otonom: Abort"| FSM
```

### 🔄 Non-Blocking 2027 İleri Kategori Durum Makinesi (`src/main.py`)

```mermaid
stateDiagram-v2
    [*] --> PREP: 180 sn Hazırlık + GO/NO-GO Ön Kontrol
    PREP --> TRANSIT_TO_SQUARE: Hakem Varış Noktası + START (Telemetri Kilidi Açık)
    TRANSIT_TO_SQUARE --> SQUARE_SEARCH: Kare 1 / Kare 2 Sınırına Giriş (+5 Bildirim)
    SQUARE_SEARCH --> SQUARE_SURFACE: 4×4 m Lawnmower Tarama & 3-Kare CV Tespiti (+15/+15/+5)
    SQUARE_SURFACE --> TRANSIT_TO_SQUARE: 1. Kare Tamam (+20) → 2. Kareye Su Altından İntikal
    SQUARE_SURFACE --> TRANSIT_TO_FINISH: Her İki Kare Tamam (+40) → Varışa Dönüş
    TRANSIT_TO_SQUARE --> GPS_FIX_SURFACE: Opsiyonel GNSS Düzeltme (≤5 Çıkış / ≤60 sn)
    GPS_FIX_SURFACE --> TRANSIT_TO_SQUARE: Konum Güncellendi / Limit Aşımında Parkur Reset
    TRANSIT_TO_FINISH --> FINISH_SURFACE: Varış Noktası ≤4 m Kabul Yarıçapı
    FINISH_SURFACE --> COMPLETED: +30 Puan + Seyir İzi Dondurma + Nihai Skor
    PREP --> ABORTED: İptal / Kritik Arıza
    TRANSIT_TO_SQUARE --> ABORTED: İptal / Sızıntı / E-Stop / 600 sn Süre Dolumu
    SQUARE_SEARCH --> ABORTED: İptal / Kritik Arıza
    TRANSIT_TO_FINISH --> ABORTED: İptal / Kritik Arıza
```

---

## ⚙️ SUNGUR D Donanım ve Fiziksel Şartname Uyumu

Tüm alt sistemler [`config/hardware_specs.yaml`](config/hardware_specs.yaml) üzerinde tanımlı olup **TEKNOFEST 2027 Madde 4 & Madde 7.2.2** sınırlarıyla tam uyumludur:

| Parametre | 2027 İleri Kategori Şartnamesi | SUNGUR D Tasarımı | Durum |
| :--- | :--- | :--- | :---: |
| **Toplam Ağırlık (Kablo Hariç)** | $\le 25.0\text{ kg}$ | **`14.5 kg`** ($10.5\text{ kg}$ güvenlik payı) | ✅ Uyumlu |
| **Azami Boyut (En / Boy / Yükseklik)** | $\le 120.0\text{ cm}$ | **`78 × 46 × 34 cm`** ($\le 120\text{ cm}$) | ✅ Uyumlu |
| **Basınç Dayanımı** | $\ge 20\text{ m}$ ($P \approx 3.02\text{ bar}$) | **`20.0 m`** O-ring sızdırmaz basınç gövdesi | ✅ Uyumlu |
| **Enerji Kaynağı & Gerilim** | Dahili batarya, $\le 50\text{ V DC}$ | **`4S LiPo 10000 mAh`** (`14.8–16.8 V DC`) | ✅ Uyumlu |
| **Hidrolik Sistem** | Kesinlikle yasak | **`hydraulics: false`** (tamamen elektromekanik) | ✅ Uyumlu |
| **Acil Durdurma (E-Stop)** | Araç üzerinde manyetik veya mekanik | **Araç üzeri manyetik/mekanik E-Stop** | ✅ Uyumlu |
| **Kablo (Tether)** | $\ge 50\text{ m}$, yalnızca telemetri | **$\ge 50\text{ m}$** tek yönlü telemetri + gerilim azaltıcı | ✅ Uyumlu |
| **Otonomi Bilgisayarı** | Araç üzeri otonomi (T3 Gemstone O1 teşvikli) | **T3 Gemstone O1 / NVIDIA Jetson Orin Nano** | ✅ Uyumlu |
| **Uçuş Kontrol Kartı** | Düşük seviye stabilizasyon | **STM32 / Pixhawk 6C** | ✅ Uyumlu |
| **İtki Sistemi** | Kılıflı (nozüllü), keskin kenarsız pervaneler | **6× BlueRobotics T200** (6 eksenli vektörel, $99\text{ N}$ ileri itki) | ✅ Uyumlu |
| **İrtifa Sensörü (Oto İrtifa)** | Zorunlu (altimetre / eko sonar / DVL) | **BlueRobotics Ping2 Altimeter / DVL** + median filtre | ✅ Uyumlu |
| **Yön & Hareket (Oto Kerteriz)** | Zorunlu (IMU / Manyetometre) | **BNO055** 9-DOF IMU + Manyetometre | ✅ Uyumlu |
| **Derinlik Sensörü** | Yardımcı basınç ölçümü | **Bar30 (MS5837-30BA)** | ✅ Uyumlu |
| **GNSS / GPS** | Zorunlu (araç üstü ≤5/60 sn veya şamandıra) | **u-blox M10 GNSS** (araç üstü, 0 ekstra çıkış hedefli) | ✅ Uyumlu |
| **Kamera & Aydınlatma** | Zorunlu kamera + görüş açısı ışığı | **Sony IMX219 1080p** (alt) + **USB HD** (ön) + **2× BlueRobotics Lumen** | ✅ Uyumlu |

---

## 🖥️ Madde 7.2.3 Uyumlu Komuta Kontrol Yazılımı (K-K / GCS)

<div align="center">
  <img src="docs/images/sungur_d_gcs_showcase.jpg" alt="SUNGUR D Madde 7.2.3 Komuta Kontrol Yazılımı (GCS)" width="96%" />
  <br/>
  <sub><i>SUNGUR D Komuta Kontrol Yazılımı (K-K) — Çevrimdışı taktik harita, mesafe cetveli, canlı telemetri, seyir izi ve donmuş hedef tespit kartı.</i></sub>
</div>

<br/>

Sıfır ağır dış bağımlılıkla (yalnızca Python standart kütüphanesi `ThreadingHTTPServer` + `src/gcs_web/index.html`) çalışan **SUNGUR D K-K Yazılımı**, **Madde 7.1.4 Komuta Kontrol Yeterlilik Testi** için tüm isterleri eksiksiz sağlar:

| # | Madde 7.2.3 İsteri | Uygulama Detayı (`src/dashboard.py` & `src/gcs_web/index.html`) | Durum |
| :-: | :--- | :--- | :---: |
| **1** | **Harita (Çevrimdışı / Çevrimiçi)** | İnternet bağlantısız HTML5 Canvas taktik harita + opsiyonel Leaflet katmanı; Kare 1/2, Separatör, Varış (4 m) | ✅ |
| **2** | **Mesafe Cetveli** | Haritada herhangi iki nokta arası veya tek tıkla **"Son Nokta ↔ Varış Ölç"** (Haversine & Öklid, metre) | ✅ |
| **3** | **Rota Noktaları (≥3 Waypoint)** | Koordinat girişi veya haritaya tıklayarak ≥3 waypoint oluşturma + ayrı **Hakem Varış Noktası** girişi | ✅ |
| **4** | **Görevi Başlat / İptal Et** | Hakem başlatma ve anlık acil iptal butonları (`/api/mission/start`, `/api/mission/cancel`) | ✅ |
| **5** | **Canlı Bilgi Ekranı (Telemetri)** | Ayrı panelde anlık konum (WGS84 & NED), **Oto İrtifa**, **Oto Kerteriz**, hız, batarya ve GPS çıkış sayacı (`X/5`, `Ys/60s`) | ✅ |
| **6** | **Canlı Kamera** | Ayrı video akışı ve bağlantı durumu paneli | ✅ |
| **7** | **Hedef Tespit Gösterimi** | Ayrı kartta donmuş tespit görüntüsü + bounding box + haritada kırmızı elmas simge + kare adı | ✅ |
| **8** | **Son Nokta & Seyir İzi Dondurma** | Varışta son nokta farklı simgeyle işaretlenir, ardından haritaya yeni nokta çizimi kilitlenir | ✅ |
| **9** | **Bonus Bildirimleri (+10 Puan)** | Otomatik **Kare Giriş Bildirimi (+5)** toast + olay günlüğü ve **Tespit Kaydı (+5)** zaman/koordinat damgası | ✅ |
| **10** | **Anti-Simülasyon Koruması** | Varsayılan **`BAĞLANTI YOK / VERİ YOK`** durumu; `--demo-replay` açıldığında belirgin kırmızı uyarı şeridi | ✅ |

### 🔌 GCS REST API Uç Noktaları (`src/dashboard.py`)

| Metot | Uç Nokta | İşlev |
| :---: | :--- | :--- |
| `GET` | `/` veya `/index.html` | Çevrimdışı/çevrimiçi Komuta Kontrol Web arayüzünü sunar. |
| `GET` | `/api/state` | Thread-safe `GCSState` anlık görüntüsü (telemetri, seyir izi, kareler, tespit, olaylar). |
| `POST` | `/api/telemetry` | Araçtan (veya SIL simülatöründen) gelen canlı telemetri paketini işler. |
| `POST` | `/api/waypoints` | Rota noktalarını (≥3 waypoint) ve hakemin belirlediği `finish_point` hedefini günceller. |
| `POST` | `/api/mission/start` | `MISSION_START_CMD` olayını kaydeder ve otonom görev başlatma kancasını tetikler. |
| `POST` | `/api/mission/cancel` | `MISSION_CANCEL_CMD` olayını kaydeder ve acil iptal prosedürünü devreye alır. |
| `POST` | `/api/distance` | Verilen `p1` ve `p2` koordinatları arasındaki gerçek mesafeyi (`distance_m`) hesaplar. |

---

## 👁️ Görüntü İşleme, Piksel→Dünya Projeksiyonu ve Takip

<div align="center">
  <img src="docs/images/vision_output.png" alt="SUNGUR D Su Altı Görüntü İşleme ve Hedef Tespiti" width="88%" />
  <br/>
  <sub><i>Aydınlatmalı alt kamera hattı: otomatik nesne tespiti, çoklu kare doğrulama ve dünya koordinatı kestirimi.</i></sub>
</div>

<br/>

- **Modüler Algılama Hattı ([`vision.py`](src/modules/vision.py)):** Yarışma öncesi duyurulacak hedef şekil/renk/boyut bilgisine göre hızlıca yeniden eğitilebilir veya eşiklenebilir yapıda tasarlanmıştır; 2× BlueRobotics Lumen aydınlatma şiddeti (`0–100%`) doğrudan yazılım kontrolündedir.
- **Pinhole Piksel→Dünya Projeksiyonu:** Tespit edilen hedef merkezinin `(u, v)` piksel koordinatı, kamera yatay/dikey görüş açısı (`70° × 55°`), altimetreden alınan **deniz dibine göre irtifa** (`altitude_m`) ve aracın anlık konumu/kerterizi kullanılarak yerel NED `(world_x, world_y)` ve WGS-84 `(lat, lon)` koordinatlarına dönüştürülür.
- **Sınır Dahil Kare Sınıflandırması (Madde 7.3.1):** `classify_square()` fonksiyonu `|x - c_x| <= size/2` ve `|y - c_y| <= size/2` koşuluyla kare sınır çizgisi üzerindeki tespitleri de geçerli kabul eder.
- **Çoklu Kare Yanlış Pozitif Eleme ([`tracker.py`](src/modules/tracker.py)):** `ObjectTracker(min_confirmations=3, max_world_jump_m=2.0)` yalnızca ardışık en az 3 tutarlı karede doğrulanan hedefleri kilitleyerek su altı yansıma ve kabarcık gürültüsünü eler.

---

## 🧪 6-DOF SIL Görev Simülatörü ve Doğrulama (Madde 8.2.4)

**Test ve Doğrulama Altyapısı Ödülü (Madde 8.2.4)** kapsamında geliştirilen [`src/sim_runner.py`](src/sim_runner.py), `SungurDAUV` durum makinesini gerçekçi bir kapalı çevrim kinematik modelle uçtan uca koşturarak nicel doğrulama metrikleri üretir:

| Doğrulama Metriği | SIL Koşu Sonucu | Hedef / Şartname |
| :--- | :---: | :---: |
| **Görev Tamamlama (`completed`)** | **`True`** (`FINISH_SURFACE → COMPLETED`) | 100% Tamamlama |
| **Toplam Görev Süresi (`elapsed_s`)** | **`108.5 sn`** (kalan `491.5 sn`) | $\le 600\text{ sn}$ |
| **Görev Puanı (GP) + Bonuslar (BP)** | **`100 GP + 20 BP`** (Kusursuz Seyir + Tespit + Kare Giriş) | 100 GP + 20 BP |
| **Süre Puanı + Toplam Maç Skoru** | **`81.92 SP` → `201.92 / 220.00 Puan`** | Azami 220 Puan |
| **Oto İrtifa RMSE (`altitude_rmse_m`)** | **`0.1305 m`** | $< 0.25\text{ m}$ |
| **Ekstra GPS Yüzeye Çıkışı** | **`0 / 5`** (`0.0 / 60.0 sn`) | $\le 5$ çıkış / $\le 60\text{ sn}$ |
| **Seyir İzi Dondurma (`trajectory_frozen`)** | **`True`** (`217` nokta) | Zorunlu (Madde 7.3.1) |
| **Birim & Entegrasyon Test Paketi** | **`47 / 47` Pytest Passed • `Flake8` 0 Hata** | GitHub Actions CI |

---

## 📂 Modüler Yazılım Envanteri ve Dizin Yapısı

```text
teknofest-insansiz-su-alti-sungur-d/
├── config/
│   ├── hardware_specs.yaml           # SUNGUR D 2027 donanım, sensör, batarya ve kablo limitleri
│   └── mission_profile.yaml          # 2027 İleri Kategori parkur, kareler, geofence ve zamanlayıcılar
├── src/
│   ├── main.py                       # SungurDAUV — Non-blocking 2027 durum makinesi ve ana döngü
│   ├── dashboard.py                  # Madde 7.2.3 Web/Leaflet Komuta Kontrol (K-K) sunucusu & API
│   ├── sim_runner.py                 # 6-DOF SIL görev simülatörü & Madde 8.2.4 doğrulama aracı
│   ├── gcs_web/
│   │   └── index.html                # Çevrimdışı taktik haritalı koyu denizcilik K-K arayüzü
│   └── modules/
│       ├── mission_planner.py        # SquareArea, FinishPoint, ScoreTracker (220 puan) & MissionPlanner
│       ├── navigation.py             # NED ↔ WGS-84 kinematik, ölü hesaplama, GPS füzyonu & seyir izi
│       ├── kalman_filter.py          # dt-duyarlı, aykırı değer kapılı (innovation gating) Kalman filtresi
│       ├── pid_tuner.py              # Kapalı çevrim Oto İrtifa, Oto Kerteriz (±180° wrap) & Oto Derinlik PID
│       ├── path_planner.py           # FieldBounds geofence kilidi, Bezier & 4×4 m lawnmower tarama
│       ├── vision.py                 # Pinhole piksel→dünya projeksiyonu, kare sınıflandırma & ışık kontrolü
│       ├── tracker.py                # 3 kare doğrulamalı çoklu çerçeve hedef kilidi (ObjectTracker)
│       ├── sonar.py                  # Aşağı bakan altimetre/sonar median filtre ve güven eşiği
│       ├── hardware_drivers.py       # MAVLink, Ping2, Bar30, BNO055, u-blox M10, Lumen sürücü katmanı
│       ├── communication.py          # TELEMETRY_ONLY_LOCK (Madde 7.2.2) ve telemetri paketleme
│       ├── failsafe.py               # Watchdog, GPS 5/60 sn sayacı, 50 V / 20 m / sızıntı / E-Stop koruması
│       ├── diagnostics.py            # 3 dk hazırlık penceresi için 9 alt sistemli GO/NO-GO ön kontrol
│       └── logger.py                 # Thread-safe, crash-safe .jsonl kara kutu (logs/real vs logs/sim)
├── tests/
│   ├── test_core.py                  # Temel 2027 modül birim testleri
│   ├── test_control_and_nav.py       # Kapalı çevrim PID, Kalman, navigasyon ve geofence testleri
│   ├── test_mission_and_gcs.py       # FSM, telemetri kilidi, GPS limiti, 220 puan ve GCS testleri
│   └── test_sil_and_drivers.py       # Donanım sürücü izolasyonu ve tam SIL görev doğrulama testleri
├── docs/                             # KTR, Kabiliyet Videosu, Prestij Ödülleri, Matematik & Bakım belgeleri
├── .github/workflows/ci.yml          # Python 3.11 + Flake8 + Pytest sürekli entegrasyon hattı
├── requirements.txt                  # Minimal Python bağımlılıkları (PyYAML, pytest, flake8)
└── Makefile                          # Çapraz platform run / test / lint / clean komutları
```

---

## 🚀 Hızlı Başlangıç

### 1. Kurulum
```bash
git clone https://github.com/bahattinyunus/teknofest-insansiz-su-alti-sungur-d.git
cd teknofest-insansiz-su-alti-sungur-d
pip install -r requirements.txt
```

### 2. Komuta Kontrol Yazılımını (K-K / GCS) Başlatma
```bash
# Üretim modu (anti-simülasyon uyumlu — varsayılan BAĞLANTI YOK / VERİ YOK)
python src/dashboard.py --host 127.0.0.1 --port 8080

# Yalnızca arayüz testi için belirgin uyarılı kayıtlı demo modu
python src/dashboard.py --host 127.0.0.1 --port 8080 --demo-replay
```
Tarayıcıdan **`http://127.0.0.1:8080`** adresini açarak harita, mesafe cetveli, waypoint editörü ve canlı telemetri ekranına erişebilirsiniz.

### 3. 6-DOF SIL Görev Simülatörünü Çalıştırma (Opsiyonel Canlı GCS Akışıyla)
```bash
# Bağımsız SIL doğrulama koşusu ve JSON rapor çıktısı
python src/sim_runner.py --target-square "Kare 2" --out-report logs/sil_report.json

# Çalışan GCS sunucusuna canlı SIL telemetri akışı (SIMULATION etiketiyle)
python src/sim_runner.py --target-square "Kare 2" --gcs-url http://127.0.0.1:8080
```

### 4. Testler, Lint ve `Makefile` Komutları
```bash
pytest -v tests/        # 47/47 birim, kontrol, FSM, GCS ve SIL testlerini çalıştırır
flake8 src tests        # Kod stili ve PEP-8 denetimi (max-line-length=120)

# Makefile kısayolları (Windows & Linux uyumlu)
make run                # GCS sunucusunu başlatır
make test               # Tüm pytest paketini çalıştırır
make lint               # flake8 src tests
make clean              # Önbellek ve geçici dosyaları temizler
```

---

## 📚 TEKNOFEST 2027 Takvimi, Prestij Ödülleri ve Dokümantasyon

### 📅 TEKNOFEST 2027 Yarışma Takvimi

| Tarih | Aşama | İlgili Repo Hazırlığı |
| :--- | :--- | :--- |
| **10 Ocak 2027** | Yarışma Son Başvuru Tarihi | İleri Kategori başvurusu & SUNGUR D proje tanımı |
| **5 Şubat 2027 17:00** | Teknik Yeterlilik Formu (TYF) | [`SPEC_COMPLIANCE.md`](docs/SPEC_COMPLIANCE.md) & [`architecture.md`](docs/architecture.md) |
| **31 Mart 2027 17:00** | Kritik Tasarım Raporu (**≤20 Sayfa**) + Video | [`KTR_2027_OUTLINE.md`](docs/KTR_2027_OUTLINE.md) & [`MATHEMATICS.md`](docs/MATHEMATICS.md) |
| **31 Mayıs 2027 17:00** | Kabiliyet Gösterimi Videosu (**≤5 dk Kesintisiz**) | [`KABILIYET_VIDEO_PROTOCOL_2027.md`](docs/KABILIYET_VIDEO_PROTOCOL_2027.md) & [`MAINTENANCE.md`](docs/MAINTENANCE.md) |
| **Temmuz 2027** | Finaller & **Alan Jürisi Ziyareti (30 dk)** | [`PRESTIJ_ODULLERI_2027.md`](docs/PRESTIJ_ODULLERI_2027.md) & `sim_runner.py` |

### 📖 Teknik Dokümantasyon Merkezi

| Belge | İçerik |
| :--- | :--- |
| 📋 **[SPEC_COMPLIANCE.md](docs/SPEC_COMPLIANCE.md)** | TEKNOFEST 2027 İleri Kategori madde bazlı uyumluluk matrisi |
| 🏗️ **[architecture.md](docs/architecture.md)** | SUNGUR D yazılım, aviyonik, T3 Gemstone O1 ve veri akışı mimarisi |
| 📐 **[MATH_MODELS.md](docs/MATH_MODELS.md)** | Kodla birebir uyumlu PID, Kalman, kinematik, pinhole CV ve geofence denklemleri |
| 🌊 **[MATHEMATICS.md](docs/MATHEMATICS.md)** | SUNGUR D hidrodinamik sürüklenme, kaldırma kararlılığı ($CB > CG$), 6× T200 tahsis ve enerji bütçesi |
| 🔧 **[MAINTENANCE.md](docs/MAINTENANCE.md)** | 2 dk enerjili sızdırmazlık testi (Madde 2.4.3.1), 20 m O-ring bakımı ve 3 dk maç ön kontrolü |
| 📄 **[KTR_2027_OUTLINE.md](docs/KTR_2027_OUTLINE.md)** | Kapak/içindekiler/kaynakça dahil kesin **≤20 sayfa** KTR şablonu ve video storyboard |
| 🎥 **[KABILIYET_VIDEO_PROTOCOL_2027.md](docs/KABILIYET_VIDEO_PROTOCOL_2027.md)** | 5 dk kesintisiz video çekim akışı, OBS bölünmüş ekran ve diskalifiye kontrol listesi |
| 🏆 **[PRESTIJ_ODULLERI_2027.md](docs/PRESTIJ_ODULLERI_2027.md)** | 30 dk alan jürisi pit koreografisi ve 7 Prestij Ödülü kanıt matrisi |
| 📊 **[COMPETITOR_ANALYSIS.md](docs/COMPETITOR_ANALYSIS.md)** | RoboSub, SAUVC ve ERL Emergency kıyaslamalı 2027 konumlandırma analizi |

---

<p align="center">
  <b>🔱 SUNGUR D</b> — TEKNOFEST 2027 İnsansız Su Altı Sistemleri Yarışması (İleri Kategori)
</p>

<!-- ARAT-DYNAMICS-BRAND -->
<div align="center">

<h3>🔱 SUNGUR D — TEKNOFEST</h3>

<p>
  <i>Millî Teknoloji Hamlesi yolunda, yerli ve milli teknolojinin öncü projesi. 🇹🇷</i>
</p>

<p>
  <a href="https://github.com/ARAT-DYNAMICS">
    <img src="https://img.shields.io/badge/ARAT_DYNAMICS-ENGINEERING-0B1F3A?style=for-the-badge" alt="Arat Dynamics Engineering" />
  </a>
  <a href="https://github.com/bahattinyunus/teknofest-insansiz-su-alti-mavi-vatan#readme">
    <img src="https://img.shields.io/badge/TEKNOFEST-%C4%B0DA-C8102E?style=for-the-badge" alt="TEKNOFEST: TEKNOFEST" />
  </a>
  <a href="LICENSE">
    <img src="https://img.shields.io/badge/OPEN_SOURCE-ARAT_DYNAMICS-1E293B?style=for-the-badge" alt="Open source by Arat Dynamics" />
  </a>
</p>

<p>
  <strong>Building What Comes Next</strong><br/>
  <sub>Tasarım &amp; Mühendislik: <a href="https://github.com/ARAT-DYNAMICS"><strong>Arat Dynamics</strong></a> &nbsp;·&nbsp; <a href="https://github.com/bahattinyunus"><strong>Bahattin Yunus ÇETİN</strong></a></sub>
</p>

<p>
  <sub><a href="https://github.com/bahattinyunus/teknofest-insansiz-su-alti-mavi-vatan#readme">↑ Başa Dön</a></sub>
</p>

</div>
<!-- /ARAT-DYNAMICS-BRAND -->
