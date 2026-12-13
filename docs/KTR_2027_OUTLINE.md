# 📋 SUNGUR D — TEKNOFEST 2027 Kritik Tasarım Raporu (KTR) Hazırlık Planı ve Sayfa Bütçesi

> [!CAUTION]
> **KESİN ELENME KURALI (TEKNOFEST 2027 Teknik Şartnamesi V1):**
> - **Teslim Tarihi:** **31 Mart 2027, Saat 17:00** (KYS üzerinden tek PDF dosya).
> - **Üst Sayfa Sınırı:** **Maksimum 20 sayfa** — **Kapak, İçindekiler, Şekiller/Tablolar Listesi, Kaynakça ve Ekler DAHİLDİR.**
> - **20 sayfayı (21+ sayfa) aşan raporlar değerlendirmeye alınmadan DOĞRUDAN ELENİR.**
> - **Hedefimiz:** Tam **20 sayfa** (güvenlik payı için nihai mizanpajda 19–20 sayfa aralığında kilitlenecektir).

---

## 1. Sayfa Bütçesi Özeti (Toplam: 20 / 20 Sayfa)

| Bölüm No | Bölüm Başlığı | Hedef Sayfa Aralığı | Ayrılan Sayfa | Sorumlu Birim |
| :---: | :--- | :---: | :---: | :--- |
| **0** | Kapak Sayfası (Takım Adı, ID, Kategori, SUNGUR D Render) | Sayfa 1 | **1,0** | Proje Yönetimi |
| **0.1** | İçindekiler, Kısaltmalar ve Yönetici Özeti | Sayfa 2 | **1,0** | Proje Yönetimi |
| **1** | Görev Analizi ve Sistem Mimarisi (2027 İleri Kategori Uyumu) | Sayfa 3 | **1,0** | Sistem Mühendisliği |
| **2** | Mekanik Tasarım ve 20 m Basınç Gövdesi (Sızdırmazlık & FEM) | Sayfa 4–6 | **3,0** | Mekanik Ekibi |
| **3** | İtki Sistemi ve 6× T200 Vektörel Tahsis Matrisi | Sayfa 7 | **1,0** | Mekanik / Kontrol |
| **4** | Aviyonik, Güç Dağıtımı (≤50 V DC), E-Stop ve T3 Gemstone O1 | Sayfa 8–9 | **2,0** | Elektronik Ekibi |
| **5** | Sensör Paketi ve Veri Füzyonu (Ping2/DVL, Bar30, BNO055, M10, IMX219) | Sayfa 10–11 | **2,0** | Elektronik / Otonomi |
| **6** | Kontrol ve Otonomi Mimarisi (Oto İrtifa, Oto Kerteriz, Geofence, 600s FSM) | Sayfa 12–13 | **2,0** | Otonomi Ekibi |
| **7** | Görüntü İşleme ve Pikselden Dünyaya Konumlandırma (Pixel-to-World) | Sayfa 14 | **1,0** | Görüntü İşleme |
| **8** | Madde 7.2.3 Komuta Kontrol Yazılımı (GCS) ve Açık Kaynak Lisansları | Sayfa 15–16 | **2,0** | Yazılım / GCS |
| **9** | Test, Doğrulama (SIL / Havuz / Deniz) ve Güvenilirlik Planı | Sayfa 17 | **1,0** | Test & Doğrulama |
| **10** | Malzeme Listesi (BOM), Bütçe, Millileştirme ve Risk Matrisi (FMEA) | Sayfa 18–19 | **2,0** | Proje Yönetimi |
| **11** | Kaynakça, Standartlar ve Şartname Çapraz Kontrol Tablosu | Sayfa 20 | **1,0** | Tüm Birimler |
| — | **TOPLAM** | **Sayfa 1–20** | **20,0** | **HARD CAP: ≤20** |

> [!TIP]
> **Mizanpaj Kuralları:** A4 dikey, 10 pt okunaklı sans-serif/serif font (Calibri / Inter / Times New Roman), 1,15 satır aralığı, 1,8 cm kenar boşlukları, yüksek çözünürlüklü vektörel şemalar (SVG/300 DPI PNG). Gereksiz tam sayfa boşluklar veya düşük bilgi yoğunluklu süslemeler yasaktır.

---

## 2. Bölüm Bazlı Detaylı İçerik Planı (SUNGUR D)

### Sayfa 1 — Kapak Sayfası (1,0 Sayfa)
- TEKNOFEST 2027 İnsansız Su Altı Sistemleri Yarışması — **İleri Kategori** başlığı.
- Takım Adı, Takım ID, Araç Adı (**SUNGUR D**), Danışman ve Takım Üyeleri rol tablosu.
- SUNGUR D izometrik CAD render görseli ve temel kimlik kartı (`120 cm`, `14.5 kg`, `20 m` derinlik, `6× T200`, `T3 Gemstone O1 / Jetson Orin Nano`).

### Sayfa 2 — İçindekiler & Yönetici Özeti (1,0 Sayfa)
- Otomatik güncellenen kompakt İçindekiler (maks. 2 başlık seviyesi) ve kritik kısaltmalar (AUV, DVL, EKF, FSM, GCS, GNSS, PID, SIL).
- **Yönetici Özeti (≤180 kelime):** SUNGUR D'nin "Bilinmeyeni Keşfet – Otonom Keşif ve Tespit" görevine özel tasarım felsefesi, yerli işlem kartı (**T3 Gemstone O1**) uyumluluğu, sıfır hidrolikli çevre dostu mimarisi ve 2027 şartnamesine %100 uyum özeti.

### Sayfa 3 — Görev Analizi ve Sistem Mimarisi (1,0 Sayfa)
- **Yarışma Konsepti:** Deniz/kıyı ortamında 3 grup maçı + ilk 8 takım eleme turu; `180 s` hazırlık + `600 s` tam otonom görev.
- **Parkur ve Kısıtlar:** `30 m × 30 m` parkur, `1.0 m` ayırıcı güvenlik payı (`separator_margin_m`), sıralı `4 m × 4 m` görev kareleri (`Kare 1` → `Kare 2`) ve `4 m` yarıçaplı bitiş noktası (`finish_point`).
- **Otonomi & İletişim Kısıtları:** `≥50 m` yalnızca telemetri (`telemetry_only`, manuel komut kapalı) tether; araç üstü GNSS için en fazla **5 yüzeye çıkış** ve toplam **≤60 s** yüzey süresi sınırı.
- **Üst Düzey Sistem Blok Diyagramı:** Mekanik, güç, aviyonik, sensör, otonomi ve Madde 7.2.3 GCS akış diyagramı (bkz. `docs/architecture.md`).

### Sayfa 4–6 — Mekanik Tasarım ve 20 m Basınç Gövdesi (3,0 Sayfa)
- **Sayfa 4 (Şasi, Boyut ve Hidrodinamik):**
  - 3 görünüşlü teknik resim (maks. boyut `120.0 cm ≤ 120 cm`, toplam kuru ağırlık `14.5 kg ≤ 25 kg`).
  - Hidrolik sistem bulunmadığının (`hydraulics: false`) beyanı ve deniz suyu korozyon dayanımı (Eloksallı 6061-T6 alüminyum / HDPE / 316L paslanmaz bağlantı elemanları).
  - Kütle merkezi (CG) ve kaldırma merkezi (CB) hesabı, pozitif yüzdürme payı (`+0.3–0.5 kgf` güvenlik amaçlı acil yüzeye çıkış davranışı).
- **Sayfa 5 (20 m Basınç Tüpü ve Sızdırmazlık Mühendisliği):**
  - 20 m derinlik hidrostatik basınç hesabı: $P_{\text{mutlak}} = P_0 + \rho g h \approx 1.013 + (1025 \times 9.81 \times 20)/10^5 \approx 3.02\text{ bar}$ ($0.302\text{ MPa}$).
  - Akrilik/Alüminyum ana elektronik tüp et kalınlığı hesabı ve **Sonlu Elemanlar Analizi (FEM)** von Mises gerilme + burkulma (buckling) güvenlik katsayısı ($SF \ge 3.0$).
  - Çift O-ring (AS568 radyal + eksenel) kanal toleransları, WetLink/BlueRobotics penetrator sızdırmazlık tablosu ve vakum test prosedürü (`-0.5 bar`, 15 dk basınç kaybı `< 0.01 bar`).
- **Sayfa 6 (Termal Yönetim ve Montaj Kolaylığı):**
  - Kapalı tüp içi ısı dağılımı (T3 Gemstone O1 / Jetson Orin Nano + ESC + güç regülatörleri toplam termal yükü ~45–60 W), alüminyum flanş üzerinden deniz suyuna pasif ısı transferi hesabı.
  - 180 saniyelik hazırlık süresine uygun hızlı batarya değişimi ve sızdırmazlık kontrol kapağı mekanizması.

### Sayfa 7 — İtki Sistemi ve 6× T200 Vektörel Tahsis (1,0 Sayfa)
- **6× BlueRobotics T200 Konfigürasyonu:** 4 adet yatay vektörel (`±45°` surge/sway/yaw) + 2 adet dikey (heave/pitch/roll dengeleme) yerleşim şeması.
- **6-DOF İtki Tahsis Matrisi ($B$ ve Sözde-Ters $B^+$):**
  - $\boldsymbol{\tau} = B \mathbf{u}$ ve $\mathbf{u} = B^+ \boldsymbol{\tau}$ kontrol tahsisi (bkz. `docs/MATH_MODELS.md`), PWM doygunluk (saturation) ölçeklendirmesi.
- **Hidrodinamik Sürüklenme ve İtki Yeterliliği:** 16 V çalışma geriliminde T200 ileri itki (~5.25 kgf/motor), akıntılı deniz/kıyı ortamında `1.2 m/s` seyir hızında sürüklenme kuvveti karşılaştırması.

### Sayfa 8–9 — Aviyonik, Güç Dağıtımı ve Yerli İşlem Platformu (2,0 Sayfa)
- **Sayfa 8 (Güç Mimarisi ve Emniyet — ≤50 V DC & E-Stop):**
  - Araç içi **4S LiPo 10000 mAh** batarya (nominal `14.8 V DC`, tam şarj `16.8 V DC ≤ 50 V DC` şartname sınırı).
  - **Manyetik-Mekanik Acil Durdurma (E-Stop):** Araç dışından eldivenli/çıplak elle anında erişilebilir yüksek görünürlüklü acil kesici; tetiklendiğinde yüksek akımlı röle/MOSFET üzerinden tüm itici gücünü fiziksel olarak keser.
  - Güç bütçesi tablosu (normal seyir ~18–25 A, pik manevra ~45 A, 600 s görev + %40 yedek kapasite doğrulaması), ana sigorta, ters kutup koruması ve DC-DC regülatör (`5V`, `12V`) izole dağıtım şeması.
- **Sayfa 9 (Hesaplama ve Kontrol Kartları — T3 Gemstone O1 Vurgusu):**
  - **Otonomi Bilgisayarı:** Yerli **T3 Gemstone O1** (birincil hedef / yerli donanım teşviki) ve pin/yazılım uyumlu **NVIDIA Jetson Orin Nano** desteği; hafif Python 3.11 mimarisi ile donanım bağımsızlığı.
  - **Düşük Seviye Kontrol Kartı:** **STM32 / Pixhawk 6C** (gerçek zamanlı PWM/ESC sürüşü, sensör örnekleme, donanımsal watchdog).
  - Tam elektriksel bağlantı şeması (güç hatları kırmızı/siyah, veri hatları MAVLink/UART/I2C/Ethernet renk kodlu) ve `≥50 m` telemetri tether arayüzü (Fathom-X / Ethernet dönüştürücü, yalnızca tek yönlü telemetri).

### Sayfa 10–11 — Sensör Paketi ve Veri Füzyonu (2,0 Sayfa)
- **Sayfa 10 (Sensör Envanteri ve Doğruluk Tablosu):**
  - **İrtifa / Hız:** BlueRobotics Ping2 Altimeter / DVL (`target_altitude_m: 1.5 m`).
  - **Derinlik:** Bar30 MS5837-30BA (`0.2 mm` çözünürlük, 30 bar).
  - **Yönelim (AHRS):** BNO055 9-DOF IMU/Manyetometre (sert/yumuşak demir kalibrasyonu).
  - **Konum (Yüzey):** Araç üstü **u-blox M10 GNSS** (su geçirmez kubbe anten; 5 çıkış / 60 s kota koruyuculu).
  - **Görüntüleme & Aydınlatma:** Alt **Sony IMX219 1080p**, Ön **USB HD Kamera**, **2× BlueRobotics Lumen** (PWM parlaklık kontrollü).
- **Sayfa 11 (Kalman Filtresi ve Sensör Füzyonu):**
  - `src/modules/kalman_filter.py` tabanlı durum kestirimi: Bar30 + Ping2/DVL + BNO055 + aralıklı u-blox M10 GNSS düzeltmelerinin birleştirilmesi.
  - Deniz suyu tuzluluğu (`1025 kg/m³`) basınç-derinlik düzeltmesi ve su altı manyetik sapma (declination) telafisi.

### Sayfa 12–13 — Kontrol ve Otonomi Mimarisi (2,0 Sayfa)
- **Sayfa 12 (Oto İrtifa, Oto Kerteriz ve PID Ayarı):**
  - **Oto İrtifa (Auto Altitude):** Ping2/DVL irtifa verisi ve Bar30 türev sönümlemesi ile deniz tabanından `1.5 m` sabit irtifa koruma (`src/modules/navigation.py`).
  - **Oto Kerteriz (Auto Heading):** BNO055 açısal hata sarma (`[-180°, +180°]`) korumalı PID denetleyici ve akıntı bozucusuna karşı integral anti-windup mekanizması.
  - `src/modules/pid_tuner.py` ile basamak yanıtı (step-response) aşım (`<%10`) ve yerleşme süresi (`<3.5 s`) optimizasyonu.
- **Sayfa 13 (600 s Görev FSM, Geofence ve 4×4 m Tarama):**
  - **Sonlu Durum Makinesi (FSM — `src/modules/mission_planner.py`):** `INIT` → `DIVE_TO_ALTITUDE` → `TRANSIT_TO_SQUARE_1` → `SEARCH_SQUARE_1` → `CONFIRM_TARGET` → `TRANSIT_TO_SQUARE_2` → `SEARCH_SQUARE_2` → `RETURN_TO_FINISH` → `SURFACE_FINISH` (+ `GNSS_FIX` ve `FAILSAFE_SURFACE` alt durumları).
  - **Geofence Koruyucu:** `30 m × 30 m` parkur sınırları + `1.0 m` ayırıcı güvenlik payı ihlalini önleyen yumuşak/sert geri dönüş vektörü.
  - **4×4 m Tarama Stratejisi:** Alt kamera görüş alanı (FOV) ve `1.5 m` irtifaya göre örtüşmeli (%30 overlap) çim biçme (lawnmower) tarama güzergahı (`src/modules/path_planner.py`).
  - **GNSS Kota Koruyucu:** `max_surfacings: 5` ve `max_total_surface_s: 60` sınırlarını kesinlikle aşmayan donanım/yazılım sayacı (`src/modules/failsafe.py`).

### Sayfa 14 — Görüntü İşleme ve Pikselden Dünyaya Konumlandırma (1,0 Sayfa)
- **Su Altı Ön İşleme:** Bulanıklık ve mavi-yeşil renk kaymasına karşı adaptif beyaz dengesi + CLAHE kontrast iyileştirme (`src/modules/vision.py`).
- **Nesne Tespiti ve Takip:** Hafif tespit hattı + `src/modules/tracker.py` ile çoklu kare doğrulaması (yanlış pozitif engelleme).
- **Pixel-to-World Geolocation:**
  - Kamera içsel matrisi $K$ (satranç tahtası kalibrasyonu, su altı kırılma indisi $n \approx 1.333$ düzeltmesi), araç yönelimi $R(\phi,\theta,\psi)$ ve Ping2 irtifası $h$ kullanılarak piksel koordinatının $(u,v)$ dünya koordinatına $(X_w, Y_w)$ ve WGS-84 `(lat, lon)` değerine dönüşümü.

### Sayfa 15–16 — Madde 7.2.3 Komuta Kontrol Yazılımı (GCS) ve Açık Kaynak Lisansları (2,0 Sayfa)
- **Sayfa 15 (GCS Arayüz Mimarisi — `src/dashboard.py` & `src/gcs_web/index.html`):**
  - **Tek Yönlü Telemetri Kilidi:** Görev sırasında manuel komut gönderiminin yazılım ve protokol düzeyinde tamamen engellenmesi (`telemetry_only`, `manual_commands_allowed: false`).
  - **Canlı Harita ve Görev Görselleştirmesi:** Leaflet harita üzerinde aracın anlık konumu, geçmiş izi, `30×30 m` parkur sınırları, `1.0 m` ayırıcı tampon, `Kare 1` / `Kare 2` (`4×4 m`) ve `4 m` yarıçaplı bitiş dairesi.
  - **Telemetri ve Güvenlik Paneli:** Oto İrtifa / Oto Kerteriz durum ışıkları, pil gerilimi, derinlik/irtifa, GNSS çıkış sayacı (`k/5`) ve yüzey süresi (`t/60 s`), canlı kamera tespit kutuları ve simülasyon/gerçek mod ayrım bandı.
  - Yüksek çözünürlüklü GCS ekran görüntüsü (`docs/images/gcs_mockup.png`).
- **Sayfa 16 (Açık Kaynak Yazılım ve Kütüphane Lisans Beyanı — Madde 7.2.3 Zorunluluğu):**
  - Şartname gereği kullanılan tüm açık kaynak bileşenlerin sürüm, kullanım amacı ve lisans türü eksiksiz atıflanır:

| Yazılım / Kütüphane | Kullanım Amacı (SUNGUR D) | Lisans Türü | Telif / Kaynak |
| :--- | :--- | :---: | :--- |
| **Python 3.11+** | Ana otonomi ve GCS çalışma zamanı | PSF License | Python Software Foundation |
| **PyYAML (≥6.0)** | Donanım ve görev profili konfigürasyonu (`config/*.yaml`) | MIT | Kirill Simonov / YAML Team |
| **Leaflet.js** | Madde 7.2.3 etkileşimli harita ve parkur katmanı | BSD-2-Clause | Volodymyr Agafonkin |
| **OpenCV** *(sahada opsiyonel)* | Su altı görüntü ön işleme ve nesne tespiti | Apache-2.0 | OpenCV Team |
| **MAVLink / PyMAVLink** | Pixhawk 6C / STM32 telemetri protokolü | LGPL-3.0 / MIT | Dronecode / ArduPilot |
| **pytest (≥8.0)** | Otomatik birim ve entegrasyon test paketi (42+ test) | MIT | pytest-dev |
| **flake8 (≥7.0)** | Statik kod analizi ve PEP 8 kalite kapısı | MIT | PyCQA |

### Sayfa 17 — Test ve Doğrulama Planı (1,0 Sayfa)
- **Yazılım Döngüde Simülasyon (SIL — `src/sim_runner.py`):** 6-DOF hareket modeli, akıntı bozucuları, sensör gürültüsü ve 600 s görev tamamlama RMSE metrikleri.
- **Sürekli Entegrasyon (CI):** GitHub Actions üzerinde her commit'te çalışan `42+ pytest` birim/entegrasyon testi (`tests/test_core.py`, `tests/test_control_and_nav.py`, `tests/test_mission_and_gcs.py`) ve `flake8` kontrolü.
- **Kademeli Saha Test Matrisi:**
  1. Kuru masaüstü test (E-Stop, güç, sensör okumaları, GCS akışı).
  2. Basınç/vakum ve ≥2 dk sızdırmazlık tank testi.
  3. Havuz testi (6 eksen hareket, Oto İrtifa/Kerteriz basamak yanıtı, Kabiliyet Videosu provası).
  4. Deniz/kıyı saha testi (tuzlu su yüzdürme ayarı, akıntı altında 4×4 m otonom tarama ve GNSS kota doğrulaması).

### Sayfa 18–19 — BOM, Bütçe, Millileştirme ve Risk Matrisi (2,0 Sayfa)
- **Sayfa 18 (Malzeme Listesi — BOM & Millileştirme Oranı):**
  - Alt sistem bazında (Mekanik, İtki, Güç, Aviyonik/T3 Gemstone O1, Sensörler, Tether) adet, birim/toplam maliyet, tedarik durumu ve **Yerli / İthal** sınıflandırması.
  - Yerli yazılım + yerli mekanik üretim + T3 Gemstone O1 entegrasyonu ile toplam millileştirme yüzdesi özeti.
- **Sayfa 19 (Risk Analizi ve Azaltma Matrisi — FMEA):**
  - En kritik 8–10 risk (su sızıntısı, akıntıda yönelim kaybı, pusula manyetik sapması, tether dolanması, GNSS kota aşımı, batarya düşük voltaj, kamera bulanıklığı, işlemci aşırı ısınması) için Olasılık × Şiddet = Risk Puanı ve SUNGUR D'nin donanımsal/yazılımsal önlemleri.

### Sayfa 20 — Kaynakça ve Şartname Çapraz Kontrolü (1,0 Sayfa)
- Akademik referanslar (Fossen 2011 *Handbook of Marine Craft Hydrodynamics and Motion Control*, Kalman 1960, BlueRobotics T200/Bar30/Ping2 veri sayfaları, TEKNOFEST 2027 İnsansız Su Altı Sistemleri Teknik Şartnamesi V1).
- 10 satırlık kompakt **Şartname Madde → Rapor Sayfa No** çapraz kontrol tablosu (hakemlerin puanlama kriterlerini saniyeler içinde doğrulaması için).

---

## 3. KTR Video Storyboard (Tasarım ve Alt Sistem Doğrulama Videosu)

> [!NOTE]
> KTR aşamasında istenen teknik video (varsa KYS ekinde), aracın mevcut üretim, CAD/simülasyon ve alt sistem çalışma durumunu net biçimde kanıtlamalıdır. Kabiliyet Videosundan (31 Mayıs) farklı olarak burada tasarım olgunluğu ve entegrasyon ilerlemesi öne çıkar.

| Zaman | Sahne | Gösterilecek İçerik | Ses / Alt Yazı |
| :---: | :--- | :--- | :--- |
| **0:00–0:15** | Giriş & Kimlik | Takım adı, ID, SUNGUR D CAD render ve 2027 İleri Kategori hedefi | Kısa teknik tanıtım |
| **0:15–0:45** | Mekanik & 20 m Gövde | 360° CAD turu, FEM basınç analizi, gerçek şasi/tüp parçaları ve O-ring montajı | `14.5 kg`, `20 m` dayanım, sıfır hidrolik |
| **0:45–1:15** | Aviyonik, E-Stop & T3 Gemstone O1 | Elektronik tepsi, 4S LiPo (`≤16.8 V`), Manyetik E-Stop kesme testi, T3 Gemstone O1 / Pixhawk 6C | Güvenlik ve yerli işlem kartı vurgusu |
| **1:15–1:50** | Sensör & İtki Masaüstü Testi | BNO055 eğim, Bar30 basınç, Ping2 irtifa ve 6× T200 düşük devir yön testi | Canlı sensör akışı |
| **1:50–2:30** | SIL Simülasyon & Madde 7.2.3 GCS | `src/sim_runner.py` + `src/dashboard.py` üzerinde 30×30 m parkurda `Kare 1` → `Kare 2` → Bitiş otonom görevi | `telemetry_only`, GNSS `≤5/60s`, `pytest` CI geçişi |
| **2:30–2:45** | Kapanış | Kabiliyet Videosu (31 Mayıs) ve Deniz Finali takvimi | Takım logosu & iletişim |

---

## 4. KTR Teslim Öncesi Son Kontrol Listesi (31 Mart 2027, 17:00)

- [ ] **Sayfa sayısı kontrolü:** PDF son sayfası kesinlikle **≤ 20** (Kapak, İçindekiler, Kaynakça dahil).
- [ ] **Dosya formatı ve boyutu:** Tek PDF, arama yapılabilir metin (tarama değil), KYS boyut limitinin altında.
- [ ] **Şartname tutarlılığı:** `config/hardware_specs.yaml` ve `config/mission_profile.yaml` değerleri ile rapordaki tüm sayılar birebir örtüşüyor (`14.5 kg`, `120 cm`, `16.8 V DC`, `≥50 m tether`, `5 çıkış / 60 s GNSS`, `600 s görev`).
- [ ] **Madde 7.2.3 lisansları:** Kullanılan tüm açık kaynak kütüphanelerin lisansları Bölüm 8'de açıkça belirtildi.
- [ ] **Erken yükleme kuralı:** KYS sistem yoğunluğu riskine karşı **30 Mart 2027 20:00**'a kadar ön yükleme, **31 Mart 2027 12:00**'a kadar nihai onay.
