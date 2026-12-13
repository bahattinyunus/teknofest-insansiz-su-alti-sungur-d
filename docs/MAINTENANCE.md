# 🛠️ SUNGUR D — TEKNOFEST 2027 İleri Kategori: Deniz / Kıyı Saha Bakım ve Emniyet El Kitabı

Bu doküman, **SUNGUR D** otonom su altı aracının **TEKNOFEST 2027 İleri Kategori** açık deniz ve kıyı şeridi operasyonları için zorunlu sızdırmazlık testi, 20 m basınç muayenesi, E-Stop / telemetri kablosu kontrolleri ve 3 dakikalık yarışma öncesi hızlı hazırlık prosedürlerini tanımlar.

---

## 1. Madde 2.4.3.1 — 2 Dakikalık Su Altı Enerjili Sızdırmazlık Testi Prosedürü

TEKNOFEST 2027 İleri Kategori **Madde 2.4.3.1** uyarınca araç, yarışma sahasına çıkmadan önce tüm aviyonik ve güç hatları enerjili haldeyken en az **2 dakika (120 saniye)** boyunca tamamen su altında tutularak sızdırmazlık ve elektriksel güvenlik doğrulamasından geçirilmelidir.

### 1.1. Test Öncesi Ön Koşullar
1. Kuru vakum testi ($-15\text{ inHg} \approx -0.5\text{ bar}$, en az 15 dakika basınç kaybı $< 0.5\text{ inHg}$) tamamlanmış olmalıdır.
2. 4S 10000 mAh LiPo batarya voltajı ölçülmüş ($14.8\text{–}16.8\text{ V DC}$, $\le 50\text{ V DC}$) ve ana tüp içine sabitlenmiş olmalıdır.
3. Sızıntı sensörü (`leak_sensor`) uçları tüp tabanına yerleştirilmiş ve Yer Kontrol İstasyonu (YKİ/GCS) telemetri ekranında `OK` (kuru) okunuyor olmalıdır.

### 1.2. Uygulama Adımları (Minimum 120 Saniye)
1. **Enerjilendirme:** Manyetik/mekanik E-Stop devreden çıkarılır; görev bilgisayarı (T3 Gemstone O1), uçuş kontrolcü, kamera, altimetre ve telemetri bağlantısı açılır.
2. **Suya İndirme ($t = 0\text{ s}$):** SUNGUR D, test havuzuna veya kıyı test alanına tüm gövdesi ve penetratörleri tamamen su altında kalacak şekilde (en az $0.5\text{–}1.0\text{ m}$ derinlik) indirilir ve kronometre başlatılır.
3. **Hava Kabarcığı Gözlemi ($0\text{–}60\text{ s}$):** Ön/arka flanş O-ringleri, penetratör dipleri ve vakum tapası çevresinde sürekli hava kabarcığı çıkışı olup olmadığı gözlemlenir.
4. **Düşük Güçlü İtici ve Aydınlatma Kontrolü ($60\text{–}90\text{ s}$):** 6× T200 iticiye kısa süreli (%15 PWM) doğrulama darbesi verilir; LED aydınlatma %0–%50–%0 test edilir; gerilim düşümü izlenir.
5. **Telemetri ve Sızıntı İzleme ($90\text{–}120\text{ s}$):** `FailsafeSystem` üzerinden `LEAK_DETECTED`, `BATTERY_CRITICAL` veya `WATCHDOG_TIMEOUT` uyarısı oluşmadığı doğrulanır.
6. **Sudan Çıkarma ve Fiziksel Kontrol ($t \ge 120\text{ s}$):** Araç sudan çıkarılır, dış gövde kurulanır ve akrilik tüp içinden yoğuşma/nem kontrolü yapılır.

### 1.3. Madde 2.4.3.1 Onay ve İmza Çizelgesi (Sign-Off Table)

| Tarih / Saat | Test Yeri (Havuz / Kıyı) | Batarya (V) | Vakum Ön Testi (inHg / dk) | 120 s Enerjili Dalış | `leak_sensor` Durumu | Sorumlu Mühendis | Emniyet Amiri | Sonuç |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- | :--- | :---: |
| `____-__-__ __:__` | | `___._ V` | `-__ inHg / __ dk` | `[ ] ≥120 s` | `[ ] KURU` | | | `[ ] GEÇTİ / [ ] KALDI` |
| `____-__-__ __:__` | | `___._ V` | `-__ inHg / __ dk` | `[ ] ≥120 s` | `[ ] KURU` | | | `[ ] GEÇTİ / [ ] KALDI` |
| `____-__-__ __:__` | | `___._ V` | `-__ inHg / __ dk` | `[ ] ≥120 s` | `[ ] KURU` | | | `[ ] GEÇTİ / [ ] KALDI` |

> [!CAUTION]
> 120 saniyelik enerjili dalış sırasında tek bir damla sızıntı, kabarcık akışı veya `LEAK_DETECTED` alarmı görülürse test derhal **KALDI** olarak işaretlenir, E-Stop çekilir ve kök neden giderilmeden araç suya indirilmez.

---

## 2. 20 m Basınç Dayanımı — O-Ring ve Penetratör Muayenesi

SUNGUR D, $h = 20\text{ m}$ deniz suyu derinliğindeki $P = P_0 + \rho g h \approx 3.02\text{ bar}$ mutlak basınca ($2.01\text{ bar}$ gösterge) göre tasarlanmıştır.

- **Çift O-Ring Kanalı ve Sıkışma (Gland Fill):** Her dalış günü öncesinde ana elektronik tüpü ve batarya tüpündeki çift O-ringler çıkarılarak toz, tuz kristali, saç kılı veya çizik yönünden incelenir. Tasarım sıkışma oranı (%20–%30) korunur; ezilmiş veya sertleşmiş contalar yenilenir.
- **Silikon Yağlama:** O-ringler yalnızca ince bir tabaka **Molykote 111** (veya eşdeğeri su altı silikon gresi) ile yağlanır; fazla gres kum/tuz tutabileceği için temizlenir.
- **Penetratör ve Epoksi Potting Kontrolü:** 6× T200, altimetre, kamera, LED, E-Stop ve tether penetratörlerinin epoksi dolgularında çatlak/ayrılma olmadığı ve arka somunların torklu olduğu kontrol edilir.
- **Vakum Tapası:** Vakum ön testi sonrasında tapa O-ringi kontrol edilerek tam sıkılır.

---

## 3. Manyetik / Mekanik Acil Durdurma (E-Stop) ve Drop-Weight Kontrolü

- **Fiziksel Güç Kesme Testi:** Gövde üzerinde kolay erişilebilir, yüksek görünürlüklü (kırmızı/sarı) manyetik/mekanik E-Stop anahtarı çekildiğinde/basıldığında 4S LiPo ana güç barasının (ESC + iticiler) anında kesildiği ve `FailsafeSystem` üzerinde `ESTOP_ENGAGED` kilidinin aktifleştiği doğrulanır.
- **Pasif Pozitif Yüzerlik ve Drop-Weight:** Araç enerjisiz kaldığında $+0.30\text{ kgf}$ pozitif yüzerlikle kendiliğinden yüzeye çıkabilmelidir. Mekanik ağırlık bırakma (drop-weight) piminin tuz korozyonundan sıkışmadığı ve serbest hareket ettiği her dalış öncesi kontrol edilir.

---

## 4. $\ge 50\text{ m}$ Telemetri Bağlantı Kablosu (Tether) ve Gerinim Giderici Kontrolü

- **Uzunluk ve Yüzerlik:** İleri Kategori saha zarfı için en az **50 m** uzunluğundaki nötr yüzerlikli telemetri kablosu düğüm, ezilme veya dış kılıf aşınması açısından boydan boya kontrol edilir.
- **Gerinim Giderici (Strain-Relief):** Kablonun hem araç gövdesi girişindeki (Kellums çorabı / paslanmaz karabina) hem de kıyı makarasındaki mekanik gerinim gidericilerinin çekme yükünü penetratöre iletmeden şasiye aktardığı doğrulanır.
- **Telemetri-Only Kilidi (Madde 7.2.2):** Kablo üzerinden YKİ bağlantısı kurulduğunda `CommunicationSystem` modunun `AUTONOMOUS` sırasında yalnızca `ABORT` / `CANCEL` komutlarına izin verdiği ve diğer tüm yukarı yönlü (uplink) komutları `TELEMETRY_ONLY_LOCK` ile reddettiği doğrulanır.

---

## 5. 3 Dakikalık Yarışma Öncesi Hızlı Kontrol Listesi (`DiagnosticsSystem` — 9 Alt Sistem)

TEKNOFEST 2027 İleri Kategori **180 saniyelik (3 dakika)** hazırlık penceresi, `src/modules/diagnostics.py` içindeki **`DiagnosticsSystem(category="ILERI")`** deterministik GO/NO-GO kontrolüyle birebir hizalanmıştır.

### 5.1. Zaman Planlı Hazırlık Akışı (0:00 – 3:00)

| Zaman Aralığı | Aşama | Operasyon Adımları |
| :--- | :--- | :--- |
| **0:00 – 0:45** | **Mekanik & Emniyet** | Vakum tapası kapalı, E-Stop erişilebilir, tether strain-relief kilitli, kamera lensi temiz ve buğusuz. |
| **0:45 – 1:45** | **9 Alt Sistem GO/NO-GO** | `DiagnosticsSystem.run_preflight_check()` çalıştırılır; 9 zorunlu alt sistemin tamamı `OK` (`HEALTHY`) vermelidir. |
| **1:45 – 2:30** | **Hakem Görev Enjeksiyonu** | Hakemden alınan Varış Noktası (`SET_FINISH_WAYPOINT`) ve kare ziyaret sırası (`SET_VISIT_ORDER`) çevrimdışı YKİ'ye girilir; `.jsonl` kayıt oturumu açılır. |
| **2:30 – 3:00** | **Suya İndirme & Başlatma** | Araç başlangıç noktasına alınır, yüzey GNSS kilidi doğrulanır, `START` komutu ile `AUTONOMOUS` moduna geçilir ve uplink kilitlenir. |

### 5.2. `DiagnosticsSystem` 9 Zorunlu `ILERI` Alt Sistem Kontrol Tablosu

| # | `DiagnosticsSystem` Anahtarı | Fiziksel Bileşen | Kabul Kriteri (`OK`) | Durum |
| :---: | :--- | :--- | :--- | :---: |
| 1 | `altimeter` | Deniz Tabanı İrtifa Sonarı | Geçerli mesafe verisi (spike yok, Kalman hazır) | `[ ]` |
| 2 | `imu_magnetometer` | IMU ve Manyetometre | Kerteriz ($\psi$) stabil, kalibrasyon hatası yok | `[ ]` |
| 3 | `gnss` | Yüzey GNSS Alıcısı | 3D Fix mevcut, yerel NED orijini senkron | `[ ]` |
| 4 | `camera` | Aşağı Bakan Kamera | $640 \times 480$ canlı akış ve CV modeli yüklü | `[ ]` |
| 5 | `light` | Su Altı LED Aydınlatma | PWM tepkisi (`0–100%`) doğrulandı | `[ ]` |
| 6 | `battery` | 4S 10000 mAh LiPo | Voltaj $\ge 14.8\text{ V}$ (kritik eşik $> 13.2\text{ V}$, $\le 50\text{ V}$) | `[ ]` |
| 7 | `leak_sensor` | İç Sızıntı Sensörü | Kuru (`leak_detected = False`) | `[ ]` |
| 8 | `estop` | Manyetik / Mekanik E-Stop | Sağlam, test edildi, başlangıç için devrede hazır | `[ ]` |
| 9 | `tether` | $\ge 50\text{ m}$ Telemetri Kablosu | YKİ kalp atışı aktif (watchdog $\le 3.0\text{ s}$), strain-relief kilitli | `[ ]` |

---

## 6. Deniz Suyu Sonrası Korozyon ve Termal Bakım

- **Tatlı Su Durulama:** Her tuzlu su dalışından hemen sonra SUNGUR D (özellikle 6× T200 rotor yatakları, penetratör dişleri, E-Stop yuvası ve karabinalar) basınçsız tatlı su ile kapsamlı şekilde durulanır.
- **Yüzey Koruması ve Kurbanlık Anotlar:** 6061-T6 alüminyum flanş/şasi parçalarının sert eloksal (Hard Anodizing, MIL-A-8625) kaplamasında soyulma kontrolü yapılır; çinko/magnezyum kurbanlık anotlar %50 aşınmada yenilenir.
- **Termal Köprü (Cold Bridge):** Görev bilgisayarı (T3 Gemstone O1) ve ESC grubunun alüminyum arka kapağa temas eden termal pedleri her bakım periyodunda kontrol edilerek pasif su soğutmasının kesintisiz çalışması sağlanır.
