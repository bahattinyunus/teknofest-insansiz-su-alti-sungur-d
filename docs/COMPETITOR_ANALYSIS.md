# 📊 SUNGUR D — TEKNOFEST 2027 İleri Kategori: Stratejik Rakip ve Kıyaslama Analizi

Bu doküman, **SUNGUR D** otonom su altı aracının küresel açık deniz / kıyı şeridi otonom keşif ve deniz tabanı görüntü işleme (CV) yarışmalarındaki (**RoboSub**, **SAUVC**, **ERL Emergency — Sea/Coastal Domain**) önde gelen sistemlerle teknik kıyaslamasını ve 2027 İleri Kategori gereksinimleri karşısındaki gerçekçi konumlanmasını sunar.

---

## 1. Küresel Yarışma ve Sistem Kıyaslama Matrisi

| Kriter | RoboSub (Cornell CUAUV / NUS Bumblebee / Duke) | SAUVC (Team Hydronautics / Singapur) | ERL Emergency — Sea/Coastal (Vortex NTNU vb.) | **SUNGUR D (TEKNOFEST 2027 İleri)** |
| :--- | :--- | :--- | :--- | :--- |
| **Operasyon Ortamı** | Büyük yarışma havuzu (düşük akıntı, berrak su) | Olimpik havuz (2–3 m derinlik) | Kıyı / açık deniz (akıntı, bulanıklık, GPS kısıtı) | **Kıyı / Açık Deniz ($\le 20\text{ m}$, $\approx 3.02\text{ bar}$)** |
| **Kütle / Boyut Sınıfı** | 25–50 kg (ağır endüstriyel şasi) | 12–25 kg (kompakt havuz AUV) | 20–45 kg (kıyı keşif & haritalama) | **14.5 kg ($\le 25\text{ kg}$), $\le 120\text{ cm}$** |
| **Yazılım Mimarisi** | Özel Asenkron C++ / ROS 2 | ROS / ROS 2 | ROS 2 + Behavior Trees | **Yalın Modüler Python + Deterministik Durum Makinesi** |
| **Sensör Füzyonu** | EKF / ESKF + DVL + Akustik | IMU + Derinlik + Optik | EKF + DVL + Yüzey GNSS Füzyonu | **`dt`-Duyarlı İnovasyon Kapılı Kalman + NED$\leftrightarrow$WGS-84 Parakete & GPS Füzyonu** |
| **Kontrol Mantığı** | Sayısal Optimizasyon / State Feedback | PID + İtki Dağıtımı | 6-DOF PID + Akıntı Kompanzasyonu | **3 Eksenli Anti-Windup PID (`Oto İrtifa`, `[-180,180]` `Oto Kerteriz`, `Oto Derinlik`) + 6× T200 Tahsis** |
| **Arama & Rota Planlama** | Grafik Tabanlı / Dinamik Planlayıcı | Temel Waypoint Takibi | Alan Tarama (Lawnmower) + Coğrafi Çit | **1.0 m Tamponlu Coğrafi Çit (`FieldBounds`) + Bezier İntikal + $4\times 4\text{ m}$ Lawnmower Tarama** |
| **Görüntü İşleme & Konumlama** | Stereo / Derin Öğrenme (Ağır GPU) | OpenCV + Hafif CNN | Aşağı Bakan Kamera + Deniz Tabanı CV | **Aşağı Bakan Pinhole Piksel$\to$NED/WGS-84 İzdüşümü + Sınır Dahil $4\times 4\text{ m}$ Sınıflandırma** |
| **YKİ & Doğrulama** | ROS Bag / Uzaktan Arayüz | ROS Bag / Laptop | Çevrimdışı Kıyı İstasyonu + Log | **Madde 7.2.3 Çevrimdışı YKİ + Madde 7.2.2 Uplink Kilidi + Çökme Güvenli `.jsonl` Kara Kutu** |
| **İşlem Platformu** | Intel i7 / Jetson AGX Orin | Raspberry Pi / Jetson Nano | Endüstriyel x86 / Jetson Orin | **T3 Gemstone O1 Hazır Hafif Edge AI Mimarisi** |

---

## 2. Küresel Liglerden Teknik Çıkarımlar

### 2.1. RoboSub (Cornell CUAUV, NUS Bumblebee, Duke Robotics)
- **Güçlü Yönler:** Yüksek bütçeli özel DVL, akustik pinger dizileri ve ROS 2 üzerinde çok katmanlı davranış ağaçları (Behavior Trees) ile karmaşık havuz görevlerini çözerler.
- **SUNGUR D Konumlanması:** RoboSub araçları genellikle 25–50 kg bandında olup havuz ortamına optimize edilmiştir. SUNGUR D, 14.5 kg kompakt kütlesi ve 20 m basınç zarfıyla kıyı lojistiğine ve 3 dakikalık hızlı hazırlık penceresine (`DiagnosticsSystem` 9 alt sistem GO/NO-GO) doğrudan uyum sağlar.

### 2.2. SAUVC (Singapore AUV Challenge)
- **Güçlü Yönler:** Kısa geliştirme döngüsü, erişilebilir sensör bütçesi ve hızlı saha kalibrasyonu konusunda güçlü referanslar sunar.
- **SUNGUR D Konumlanması:** SAUVC ağırlıklı olarak havuz içi görsel hizalamaya odaklanırken, SUNGUR D açık deniz koordinat navigasyonu (`NavigationSystem`), yüzey GPS kota takibi (en fazla 5 çıkış / 60 saniye — `FailsafeSystem`) ve saha seperatör tamponu (`FieldBounds`) gibi kıyı şartnamesi gereksinimlerini doğrudan çekirdek mimaride barındırır.

### 2.3. ERL Emergency — Sea/Coastal Domain (Avrupa Deniz Robotiği Ligi)
- **Güçlü Yönler:** Gerçek kıyı/liman suyunda otonom alan tarama, deniz tabanı hedef tespiti, jeo-konumlama (geolocation) ve su altı haberleşme kısıtları altında tam otonomi açısından TEKNOFEST 2027 İleri Kategori'ye en yakın küresel kıyaslama ligidir.
- **SUNGUR D Konumlanması:** ERL takımlarının kullandığı boustrophedon (lawnmower) alan tarama ve piksel-dünya izdüşümü prensipleri, SUNGUR D'de `PathPlanner.generate_square_search_pattern()` ve `VisionSystem.project_pixel_to_world()` ile doğrudan uygulanmıştır.

---

## 3. SUNGUR D'nin Gerçekleştirilmiş 2027 Avantajları (Dürüst Mühendislik Özeti)

SUNGUR D'nin rekabet avantajı, kağıt üzerindeki karmaşık iddialardan değil, `src/modules/` içinde fiilen geliştirilmiş ve doğrulanmış modüler mimarisinden gelir:

1. **Coğrafi Çitli Arama ve Yumuşak İntikal (`path_planner.py`):**
   - `FieldBounds`, tüm rota noktalarını $1.0\text{ m}$ seperatör emniyet payı içinde tutar; `PathPlanner` kuadratik Bezier intikal eğrileri, $4\times 4\text{ m}$ kare içi boustrophedon tarama (`swath_m = 1.2 m`, `altitude_m = 1.5 m`) ve ivme sınırlı hız profili üretir.
2. **Madde 7.2.3 Tam Çevrimdışı YKİ ve Madde 7.2.2 Uplink Kilidi (`communication.py`):**
   - İnternet bağlantısına sıfır bağımlılıkla çalışan yerel YKİ mimarisi, `AUTONOMOUS` moduna geçildiğinde `TELEMETRY_ONLY_LOCK` uygular; yalnızca `ABORT`/`CANCEL` komutlarına izin verir ve yetkisiz tüm uplink girişimlerini denetim sayacına (`unauthorized_uplink_attempts`) kaydeder.
3. **Çökme Güvenli `.jsonl` Kara Kutu ve Doğrulama Altyapısı (`logger.py`):**
   - `DataLogger`, iş parçacığı güvenli (thread-safe) ve $O(1)$ eklemeli `.jsonl` kayıtları anlık `flush()` ile diske yazar; gerçek donanım (`logs/real/`) ile simülasyon (`logs/sim/`) verilerini otomatik ayırır ve Madde 8.2.4 Test & Doğrulama kanıtı olarak `*_summary.json` raporu üretir.
4. **Sınırlar Dahil Deniz Tabanı CV Konumlandırma (`vision.py`):**
   - Sentetik/rastgele tespit kısayolları barındırmayan `VisionSystem`, gerçek CV çıkarımlarını iğne deliği modeliyle NED ve WGS-84 koordinatlarına yansıtır ve Madde 7.3.1 uyarınca sınır çizgisi dahil $4\times 4\text{ m}$ kare sınıflandırması yapar.
5. **T3 Gemstone O1 Donanım Hazırlığı:**
   - Ağır konteyner veya ROS 2 yığını gerektirmeyen yalın Python modül yapısı, yerli **T3 Gemstone O1** gömülü işlem kartı üzerinde düşük gecikme ve düşük güç bütçesiyle (~25 W görev bilgisayarı + uçuş kontrolcü) çalışmaya hazırdır.

### Açık Gelişim Alanları (Şeffaf Değerlendirme)
- **DVL Entegrasyonu:** Uzun süreli akıntılı kıyı intikallerinde parakete sürüklenmesini daha da azaltmak için akustik DVL hız beslemesi saha testlerinde kademeli olarak kalibre edilmektedir.
- **Bulanık Su Veri Seti:** Aşağı bakan kamera CV modeli, kıyı suyu bulanıklığı ve değişken LED aydınlatma koşulları altında gerçek havuz/deniz görüntüleriyle sürekli olarak iyileştirilmektedir.

---

## 4. Küresel Açık Kaynak Referans Kütüphanesi

SUNGUR D geliştirme sürecinde mimari kıyaslama için izlenen uluslararası açık kaynak deniz robotiği repoları:

### RoboSub (ABD & Singapur)
- **Cornell University (CUAUV):** [cuauv/software](https://github.com/cuauv/software)
- **National University of Singapore (Bumblebee):** [Bumblebee-Autonomous-Systems](https://github.com/Bumblebee-Autonomous-Systems)
- **Duke Robotics:** [DukeRobotics/robosub-ros2](https://github.com/DukeRobotics/robosub-ros2)
- **University of Florida (UF-MIL):** [uf-mil/mil](https://github.com/uf-mil/mil)
- **Ohio State University (OSU-UWRT):** [osu-uwrt/riptide_setup](https://github.com/osu-uwrt/riptide_setup)

### SAUVC (Singapur)
- **SAUVC Official:** [sauvc/rulebook](https://github.com/sauvc/rulebook)
- **Team Hydronautics (BMSTU):** [hydronautics-team/stingray](https://github.com/hydronautics-team/stingray)

### ERL Emergency & Avrupa Kıyı / Açık Deniz Robotiği
- **Vortex NTNU (Norveç):** [vortexntnu/vortex-auv](https://github.com/vortexntnu/vortex-auv)
- **BYU AUVSI (Path & Navigation):** [byu-auvsi/metis](https://github.com/byu-auvsi/metis) | [byu-auvsi/theseus](https://github.com/byu-auvsi/theseus)
- **BlueRobotics ArduSub & Ping Ekosistemi:** [bluerobotics/ardusub](https://github.com/bluerobotics/ardusub)
