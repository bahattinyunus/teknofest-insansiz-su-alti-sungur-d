# 📋 TEKNOFEST 2027: Teknik Şartname Uyum Raporu (SUNGUR D — İleri Kategori)

Bu doküman, **SUNGUR D** otonom su altı aracının **TEKNOFEST 2027 İnsansız Su Altı Sistemleri Yarışması (İleri Kategori)** teknik şartnamesine tam uyumunu özetler.

---

## 1. Mekanik, Elektriksel ve Emniyet Kriterleri

| Kriter | 2027 Şartname Gereksinimi | SUNGUR D Uygulaması | Durum |
| :--- | :--- | :--- | :---: |
| **Kategori & Ortam** | İleri Kategori — Deniz / Kıyı | `sea_coastal` tuzlu su dayanımlı tasarım | ✅ |
| **Derinlik Dayanımı** | Su altı deniz operasyonuna uygun | 20.0 m derinlik derecelendirmesi | ✅ |
| **Maksimum Boyut** | ≤ 120 cm | 120.0 cm (en uzun ayrıt) | ✅ |
| **Ağırlık** | ≤ 25 kg | 14.5 kg | ✅ |
| **Hidrolik Sistem** | Çevre güvenliği gereği yasak | Sıfır hidrolik (`hydraulics: false`) | ✅ |
| **Güç Kaynağı & Gerilim** | Araç içi batarya, ≤ 50 VDC | 4S LiPo 10000 mAh, maks. 16.8 VDC | ✅ |
| **Acil Durdurma (E-Stop)** | Araç üzerinde harici erişilebilir | Manyetik-mekanik acil kesici (`vehicle`) | ✅ |
| **Tether (Kablo)** | Zorunlu, ≥ 50 m, yalnızca telemetri | ≥ 50.0 m, `telemetry_only` (manuel komut kapalı) | ✅ |

---

## 2. Görev ve Parkur Uyumu (Bilinmeyeni Keşfet – Otonom Keşif ve Tespit)

| Parametre | 2027 Şartname Kuralı | SUNGUR D Konfigürasyonu | Durum |
| :--- | :--- | :--- | :---: |
| **Lig Yapısı** | 3 grup maçı + ilk 8 eleme | `group_matches: 3`, `knockout_top_n: 8` | ✅ |
| **Hazırlık & Görev Süresi** | 180 sn hazırlık + 600 sn görev | `prep_time_s: 180`, `mission_time_s: 600` | ✅ |
| **Parkur Sınırları** | 30 m × 30 m, 1 m ayırıcı pay | `x: [0, 30]`, `y: [0, 30]`, `separator_margin_m: 1.0` | ✅ |
| **Görev Kareleri** | 4 m × 4 m hedef kareler (sıralı) | `Kare 1` (10, 12) → `Kare 2` (20, 22), `size_m: 4.0` | ✅ |
| **Bitiş Alanı** | 4 m yarıçaplı bitiş noktası | `finish_point: (5.0, 5.0)`, `radius_m: 4.0` | ✅ |
| **Manuel Müdahale** | Görev sırasında yasak | `manual_commands_allowed: false` | ✅ |
| **Araç Üstü GNSS Sınırı** | En fazla 5 çıkış, toplam ≤ 60 sn | u-blox M10 GNSS, yazılımsal kota koruyucu (`5 / 60s`) | ✅ |

---

## 3. Zorunlu Otonomi Fonksiyonları ve Yer Kontrol İstasyonu

### Oto İrtifa (Auto Altitude) & Oto Kerteriz (Auto Heading)
- **Oto İrtifa:** BlueRobotics Ping2 Altimeter / DVL ve Bar30 MS5837-30BA verileri Kalman filtresiyle birleştirilerek deniz tabanından hedef irtifa (`target_altitude_m: 1.5`) korunur.
- **Oto Kerteriz:** BNO055 IMU/Manyetometre geri beslemesi ve PID denetleyici ile hedef yönelim (`target_heading_deg: 0.0`) akıntı altında stabilize edilir.

### Madde 7.2.3 — Web / Leaflet Yer Kontrol İstasyonu (GCS)
- Araç konumu (enlem/boylam ve yerel X-Y), iz geçmişi, parkur sınırları, 4×4 m görev kareleri ve 4 m bitiş dairesi **Leaflet** tabanlı web arayüzünde gerçek zamanlı gösterilir.
- İletişim **tek yönlü telemetri (`telemetry_only`)** prensibine uygundur; GCS üzerinden araca manuel sürüş komutu gönderilemez.

### Yerli Donanım Desteği (T3 Gemstone O1)
- Otonomi yazılımı, **T3 Gemstone O1** (ve alternatif olarak NVIDIA Jetson Orin Nano) üzerinde ek ağır bağımlılık gerektirmeden çalışacak şekilde tasarlanmıştır.

---

## 4. 2027 Takvimi ve Prestij Ödülleri Uyumu

- **Takvim Aşamaları:** Başvuru → ÖTR → KTR → AİYV (Oto İrtifa / Oto Kerteriz & Emniyet doğrulaması) → Deniz/Kıyı Finali (3 grup maçı + ilk 8 eleme).
- **Prestij Ödülleri:** En Özgün Yazılım, En Özgün Tasarım, Yerli Donanım (T3 Gemstone O1) ve En İyi Takım Ruhu kriterleri doğrudan tasarım ve CI/CD süreçlerine entegre edilmiştir.

> [!IMPORTANT]
> SUNGUR D, TEKNOFEST 2027 İnsansız Su Altı Sistemleri Yarışması İleri Kategori teknik şartnamesindeki tüm mekanik, elektriksel, otonomi ve emniyet kurallarına %100 uyumlu olacak şekilde yapılandırılmıştır.
