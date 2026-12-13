# 🏗️ Sistem Mimarisi: SUNGUR D (TEKNOFEST 2027 İleri Kategori)

Bu doküman, **SUNGUR D** otonom su altı aracının **"Bilinmeyeni Keşfet – Otonom Keşif ve Tespit"** görevi için geliştirilen yazılım, kontrol, sensör füzyonu ve yer kontrol istasyonu mimarisini detaylandırır.

---

## 🧠 Otonom Karar Mekanizması (Event-Driven FSM)

SUNGUR D, 180 sn hazırlık ve 600 sn görev süresi boyunca sıfır manuel müdahale (`manual_commands_allowed: false`) ile çalışan bir **Sonlu Durum Makinesi (FSM)** yürütür:

```mermaid
graph TD
    A["PREP / STANDBY (180s)"] -->|Mission Start| B["DIVE & STABILIZE"]
    B -->|Oto Irtifa + Oto Kerteriz OK| C["TRANSIT TO SQUARE"]
    C -->|Inside 4x4m Square| D["AUTONOMOUS SURVEY & DETECT"]
    D -->|Next Square| C
    C -->|GNSS Fix Needed <=5x / <=60s| E["CONTROLLED SURFACE FIX"]
    E --> C
    D -->|All Squares Done| F["RETURN TO FINISH (r=4m)"]
    F -->|Reached| G["MISSION COMPLETE & SURFACE"]
    B -->|Failsafe / E-Stop / Low Battery| H["EMERGENCY SURFACE"]
    C -->|Failsafe| H
    D -->|Failsafe| H
```

1. **Hazırlık (Prep / Standby — 180 sn):** Sensör kalibrasyonu, parkur origin (`lat/lon`) ve görev profilinin (`config/mission_profile.yaml`) yüklenmesi, tek yönlü telemetri kontrolü.
2. **Dalış ve Stabilizasyon:** **Oto İrtifa** (`1.5 m`) ve **Oto Kerteriz** (`0.0°`) denetleyicilerinin devreye alınması.
3. **Kare İntikali & Keşif:** `Kare 1` → `Kare 2` sırasıyla 4×4 m hedeflere intikal, alt kamera (Sony IMX219) ve ön kamera (USB HD) + 2× BlueRobotics Lumen aydınlatma ile otonom tespit.
4. **Kontrollü GNSS Yüzey Düzeltmesi:** Drift belirlenen eşiği aşarsa ve GNSS kotası (`≤ 5` çıkış, toplam `≤ 60 sn`) uygunsa kontrollü yüzeye çıkış ve u-blox M10 ile konum güncelleme.
5. **Bitiş Noktasına Dönüş:** 4 m yarıçaplı bitiş dairesine (`finish_point`) ulaşım ve güvenli yüzeye çıkış.

---

## 📏 Kontrol Algoritmaları (6-DOF PID, Oto İrtifa & Oto Kerteriz)

6× BlueRobotics T200 vektörel itki konfigürasyonu, STM32 / Pixhawk 6C kontrol kartı üzerinden aşağıdaki PID kontrol halkalarıyla sürülür:

- **Oto İrtifa (Auto Altitude):** BlueRobotics Ping2 Altimeter / DVL + Bar30 MS5837-30BA füzyonu ile deniz tabanına göre sabit irtifa (`target_altitude_m: 1.5`).
- **Oto Kerteriz (Auto Heading):** BNO055 IMU ve manyetometre füzyonu ile akıntı bozucularına karşı sabit yönelim (`target_heading_deg: 0.0`).
- **Roll / Pitch Stabilizasyonu:** Deniz/kıyı dalga etkilerine karşı aktif dengeleme.

$$u(t) = K_p e(t) + K_i \int_{0}^{t} e(\tau)\,d\tau + K_d \frac{de(t)}{dt}$$

---

## 👁️ Algılama ve Sensör Füzyonu Katmanı

- **Kalman Filtresi (`kalman_filter.py`):** Bar30 derinlik, Ping2 irtifa ve BNO055 IMU verilerini birleştirerek gürültüden arındırılmış durum kestirimi sağlar.
- **Görüntü İşleme (`vision.py` & `tracker.py`):** Alt kamera (Sony IMX219 1080p) ve ön kamera (USB HD) ile deniz tabanı hedeflerinin tespiti; 2× BlueRobotics Lumen ile düşük görüşlü kıyı sularında tutarlı aydınlatma.
- **Akustik & İrtifa (`sonar.py`):** Ping2 Altimeter / DVL verileri ile deniz tabanı yüksekliği ve engel mesafesi analizi.
- **Emniyet (`failsafe.py`):** 16.8 VDC 4S LiPo batarya voltaj izleme, sızıntı tespiti, araç içi manyetik-mekanik E-Stop, parkur sınırı (`30×30 m`, `1 m` pay) ihlal koruması ve GNSS yüzey kotası takibi.

---

## 🛰️ Madde 7.2.3 Web / Leaflet GCS ve Donanım Topolojisi

```mermaid
graph LR
    Sensors["BNO055 / Bar30 / Ping2 DVL / u-blox M10"] --> FC["STM32 / Pixhawk 6C"]
    Cameras["IMX219 Bottom + USB HD Front"] --> SBC["T3 Gemstone O1 / Jetson Orin Nano"]
    SBC <--> FC
    FC --> Thrusters["6x BlueRobotics T200"]
    FC --> Lights["2x BlueRobotics Lumen"]
    SBC -.->|"Telemetry Only (>=50m Tether)"| GCS["Madde 7.2.3 Web / Leaflet GCS"]
```

- **T3 Gemstone O1 Uyumluluğu:** Otonomi yazılımı, yerli **T3 Gemstone O1** kartı ile tam uyumlu olacak şekilde saf Python + minimal bağımlılıklarla (`requirements.txt`) yapılandırılmıştır.
- **Tek Yönlü Telemetri:** `dashboard.py` üzerinden sunulan Madde 7.2.3 Web/Leaflet GCS, yalnızca araçtan gelen telemetriyi harita ve gösterge panellerine yansıtır; araca manuel komut göndermez.
