# 🏆 SUNGUR D — TEKNOFEST 2027 Alan Jürisi ve Prestij Ödülleri Hazırlık Rehberi

Bu doküman, **TEKNOFEST 2027 İnsansız Su Altı Sistemleri Yarışması (İleri Kategori)** kapsamında gerçekleştirilecek **Alan Jürisi Ziyareti (Madde 8.1)** ve **7 Prestij Ödülü (Madde 8.2 & 8.3)** için **SUNGUR D** takımının somut kanıt matrisini ve saha uygulama planını tanımlar.

---

## 1. Alan Jürisi Ziyareti Protokolü (Madde 8.1)

> [!CAUTION]
> **ZORUNLU SAHA KURALLARI (Madde 8.1):**
> - **Maksimum Süre:** Takım pit/stand alanında **en fazla 30 dakika**.
> - **Sunum Formatı:** **Masa başı / Slayt (PowerPoint) sunumu YASAKTIR.** Jüri doğrudan aracın başında, fiziksel donanım, canlı yazılım/loglar ve mühendislik kanıtları üzerinden soru-cevap ile değerlendirme yapar.
> - **Danışman Kuralı:** Ziyaret sırasında **takım danışmanı KESİNLİKLE KONUŞAMAZ**, sorulara müdahale edemez veya ipucu veremez. Tüm teknik açıklamalar yalnızca yarışmacı öğrenciler tarafından yapılır.

### 1.1. 30 Dakikalık Pit Ziyareti Akış Planı

| Dakika | Aşama | Konuşmacı | Gösterilecek Somut Kanıt |
| :---: | :--- | :--- | :--- |
| **00–03** | Hızlı Sistem Özeti | Takım Kaptanı | SUNGUR D başında 60 sn özet: `14.5 kg`, `20 m` derinlik, sıfır hidrolik, `T3 Gemstone O1`, 2027 deniz/kıyı uyumu. |
| **03–09** | Mekanik, 20 m Gövde & Emniyet | Mekanik Lideri | Açık elektronik tepsi, çift O-ring/penetrator, FEM basınç çıktısı, Manyetik E-Stop fiziksel kesme gösterimi. |
| **09–15** | Aviyonik, Millileştirme & Sensörler | Elektronik Lideri | `T3 Gemstone O1` / Pixhawk 6C yerleşimi, 4S LiPo (`≤16.8 V DC`), Ping2/DVL, Bar30, BNO055, u-blox M10 GNSS, BOM yerlilik tablosu. |
| **15–22** | Kontrol, Otonomi & Madde 7.2.3 GCS | Otonomi / Yazılım Lideri | Canlı `src/dashboard.py` ekranı, Oto İrtifa/Kerteriz basamak yanıt grafikleri (`pid_tuner.py`), 600 s FSM ve `telemetry_only` kilidi. |
| **22–26** | Test Altyapısı, CI/CD & Loglar | Test & Doğrulama Sorumlusu | `src/sim_runner.py` canlı çalıştırma, GitHub Actions CI yeşil geçişi (`42+ pytest`), `.jsonl` kara kutu kayıtları ve RMSE raporu. |
| **26–30** | Takım Sürdürülebilirliği & Jüri Soruları | Tüm Ekip | 3 yıllık yol haritası, bilgi aktarımı klasörü ve jürinin derinleştirici teknik sorularına yanıt. |

### 1.2. Pit Alanı Fiziksel ve Dijital Materyal Kontrol Listesi (Madde 8.1.4)

- **Fiziksel Donanım ve Görsel Materyaller:**
  - [ ] **SUNGUR D aracı** pit masasında temiz, kuru ve iç tepsisi kolayca sergilenebilir durumda.
  - [ ] **Yedek alt sistemler / kesit parçalar:** Yedek O-ring seti, 3D/CNC prototip parçalar, T3 Gemstone O1 kartı görünür konumda.
  - [ ] **A3 lamine teknik panolar (slayt yerine araç başı referans):**
    1. Sistem Mimarisi & Elektriksel Blok Şema (`≤50 V DC`, E-Stop, Tether).
    2. 20 m Basınç Tüpü FEM Gerilme/Burkulma Sonucu & Ağırlık/Yüzdürme Dengesi.
    3. Oto İrtifa & Oto Kerteriz Basamak Yanıtı (Step-Response) Grafikleri.
    4. Millileştirme Oranı & 3 Yıllık Sürdürülebilirlik Yol Haritası.
  - [ ] **Basılı Mühendislik Klasörü:** KTR PDF çıktısı, BOM & maliyet tablosu, test föyleri, bakım kayıtları (`docs/MAINTENANCE.md`).
- **Dijital Kanıtlar (Pit Dizüstü Bilgisayarında — Çevrimdışı Çalışır!):**
  - [ ] `python src/dashboard.py` canlı/kayıtlı telemetri tekrar oynatma (replay) hazır.
  - [ ] `python src/sim_runner.py` tek komutla çalıştırılabilir durumda.
  - [ ] `pytest -v tests/` çevrimdışı çalıştırılıp `42+` testin tamamının geçtiği canlı gösterilebilir.
  - [ ] Önceki havuz/deniz testlerinden üretilmiş `.jsonl` log dosyaları ve RMSE doğrulama raporları.
  - [ ] GitHub commit geçmişi ve CI/CD ekran görüntüleri (internet kesintisine karşı yerel kopya).

---

## 2. 7 Prestij Ödülü Somut Kanıt Matrisi (Madde 8.2 & 8.3)

| # | Prestij Ödülü | Jüri Değerlendirme Odağı | SUNGUR D Somut Kanıtları ve Repo Referansları | Pit Alanında Gösterim |
| :-: | :--- | :--- | :--- | :--- |
| **1** | **Özgün Tasarım Ödülü** | Yenilikçi mühendislik, özgün mekanik/elektronik mimari, **T3 Gemstone O1** / yerli kontrol kartı teşviki | • **T3 Gemstone O1** yerli işlem platformu entegrasyonu (`config/hardware_specs.yaml`)<br>• `14.5 kg` (`≤25 kg` sınırının %42 altında) hafif, sıfır hidrolikli, `20 m` derinlik dayanımlı hidrodinamik şasi<br>• 180 sn hazırlık süresine özel modüler hızlı açılır elektronik tepsi ve araç üstü manyetik-mekanik E-Stop | Açık şasi + T3 Gemstone O1 yerleşimi + FEM ve CG/CB analizi |
| **2** | **Kontrol ve Otonomi Ödülü** | Kararlı denetim, sensör füzyonu, otonom görev zekası, K-K yazılım kalitesi | • **Oto İrtifa** (`1.5 m`) & **Oto Kerteriz** (`0°`) PID denetimi ve aşım/yerleşme basamak yanıt logları (`src/modules/navigation.py`, `src/modules/pid_tuner.py`)<br>• Kalman sensör füzyonu (`src/modules/kalman_filter.py`)<br>• 600 s FSM, `30×30 m` Geofence, 4×4 m tarama ve GNSS `5 çıkış / 60 s` kota koruyucusu (`src/modules/mission_planner.py`, `src/modules/failsafe.py`)<br>• Madde 7.2.3 Web/Leaflet GCS (`src/dashboard.py`, `src/gcs_web/index.html`) | Canlı `dashboard.py` + `pid_tuner.py` basamak yanıt grafikleri |
| **3** | **Alt Sistem Millileştirme Ödülü** | Yerli donanım/yazılım oranı, ithal bağımlılığın azaltılması | • Yerli **T3 Gemstone O1** otonomi bilgisayarı desteği<br>• %100 yerli geliştirilen otonomi, görüntü işleme, 6-DOF SIL simülatörü ve Madde 7.2.3 GCS yazılım yığını (`src/`)<br>• Yerli tasarım ve üretim güç dağıtım kartı (PDB), mekanik gövde, CNC alüminyum flanşlar ve kablo/tether entegrasyonu | Alt sistem bazlı Yerli/İthal BOM tablosu + yerli kart/parça örnekleri |
| **4** | **Test ve Doğrulama Altyapısı Ödülü** | Sistematik doğrulama, simülasyon, otomatik test, veri kayıt ve analiz disiplini | • 6-DOF SIL simülatörü (`src/sim_runner.py`) ile akıntı ve sensör gürültüsü altında görev doğrulaması<br>• **GitHub Actions CI/CD** hattında her değişiklikte koşan **42+ `pytest`** birim/entegrasyon testi (`tests/test_core.py`, `tests/test_control_and_nav.py`, `tests/test_mission_and_gcs.py`) + `flake8` kalite kapısı<br>• Çökme dayanımlı (crash-safe) `.jsonl` telemetri kara kutusu (`src/modules/logger.py`) ve RMSE hata raporları | Canlı `pytest` çalıştırma + `sim_runner.py` + `.jsonl` log & RMSE tablosu |
| **5** | **Görsel Tasarım Ödülü** | Endüstriyel estetik, ergonomi, kablo düzeni, güvenlik işaretlemeleri, arayüz tasarımı | • SUNGUR D bütünsel görsel kimliği ve akışkan hidrodinamik dış form<br>• Renk kodlu kablolama, etiketli konnektörler ve yüksek görünürlüklü kırmızı/sarı acil durdurma (E-Stop) işaretlemesi<br>• Koyu tema, yüksek kontrastlı deniz/kıyı okunabilirliğine sahip modern Leaflet GCS arayüzü (`src/gcs_web/index.html`)<br>• Düzenli, marka bütünlüklü pit alanı ve A3 teknik panolar | Araç dış/iç işçilik incelemesi + canlı GCS arayüzü |
| **6** | **Takım Ruhu ve Sürdürülebilirlik Ödülü** | Kurumsal süreklilik, bilgi aktarımı, ekip içi uyum, 3 yıllık iş/gelişim planı | • **3 Yıllık Sürdürülebilirlik ve İş Planı (2027–2029):** 2027 İleri Kategori → 2028 Tam Yerli İtki/DVL Prototipi → 2029 Ticari/Akademik Deniz Gözlem Platformu<br>• Yeni üye adaptasyon ve bakım kılavuzları (`docs/MAINTENANCE.md`, `docs/architecture.md`, `docs/MATH_MODELS.md`)<br>• Açık kaynaklı Git iş akışı, şeffaf görev dağılımı ve kritik rollerde yedeklilik (bus-factor ≥ 2) | 3 yıllık yol haritası panosu + Git katkı grafiği + bakım/devir klasörü |
| **7** | **Danışmanlık ve Liderlik Ödülü** | Etkin akademik/teknik mentorluk, emniyet kültürü, öğrenci özerkliği | • Danışman rehberliğinde tanımlı mühendislik kapıları (ÖTR → KTR → Havuz → Deniz inceleme kurulları)<br>• Öğrenci liderliğinde karar alma ve Madde 8.1 pit kuralına tam uyum (danışman sahada gözlemci, konuşmaz)<br>• İş sağlığı/güvenliği (LiPo şarj/depolama, havuz/deniz dalış emniyeti) ve akademik-sanayi iş birliği ağı | Haftalık teknik inceleme tutanakları + emniyet kontrol formları |

---

## 3. Ödül Bazlı Hızlı Jüri Soru-Cevap Hazırlığı

1. **"T3 Gemstone O1 ile Jetson Orin Nano arasında geçiş yaparken yazılımınızda ne değişiyor?"**
   - *Yanıt:* Otonomi yığınımız saf Python 3.11 + minimal bağımlılık (`PyYAML`) üzerine kurulu modüler mimaridedir (`src/main.py`). Donanım soyutlama katmanı sayesinde aynı kod tabanı T3 Gemstone O1 üzerinde ek ağır çerçeve gerektirmeden çalışır.
2. **"Görev sırasında tether üzerinden manuel komut gönderilmediğini nasıl garanti ediyorsunuz?"**
   - *Yanıt:* Hem `config/mission_profile.yaml` (`tether_mode: telemetry_only`, `manual_commands_allowed: false`) hem de `src/dashboard.py` protokol katmanında komut gönderme uç noktaları kilitlidir; bu kural `tests/test_mission_and_gcs.py` içinde otomatik testle doğrulanır.
3. **"Araç üstü GNSS'in 5 çıkış / 60 saniye sınırını aşması nasıl engelleniyor?"**
   - *Yanıt:* `src/modules/failsafe.py` ve `src/modules/mission_planner.py` içindeki kota koruyucu her yüzeye çıkışı ve toplam yüzey süresini milisaniye hassasiyetinde sayar; sınır dolduğunda araç ek yüzeye çıkış talep etmez ve yalnızca DVL/IMU/Bar30 füzyonuyla görevi tamamlar.
4. **"20 m derinlikte su sızdırmazlığını hangi testlerle doğruladınız?"**
   - *Yanıt:* Çift O-ring ve WetLink penetrator tasarımımız 3.02 bar mutlak basınç için FEM ile doğrulandı ($SF \ge 3.0$); her dalış öncesi `-0.5 bar` vakum testi ve Kabiliyet Videosunda kanıtlanan ≥2 dk tam dalış + tüp içi kuru kontrol prosedürü uygulanır.
5. **"Takım üyeleri mezun olduğunda proje nasıl devam edecek?"**
   - *Yanıt:* 3 yıllık sürdürülebilirlik planımız kapsamında tüm tasarım, kod, test ve bakım süreçleri (`docs/MAINTENANCE.md`, GitHub CI) standartlaştırılmıştır; her alt birimde kıdemli üye + yeni dönem gölge üye modeliyle bilgi aktarımı sağlanır.
