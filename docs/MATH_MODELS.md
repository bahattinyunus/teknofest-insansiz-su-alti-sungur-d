# 🧮 SUNGUR D — TEKNOFEST 2027 İleri Kategori: Matematiksel Alt Yapı ve Modeller

Bu doküman, **SUNGUR D** otonom su altı aracının **TEKNOFEST 2027 İleri Kategori (Deniz / Kıyı Şeridi)** görevlerinde kullandığı, `src/modules/` altındaki gerçek yazılım modülleriyle birebir örtüşen matematiksel modelleri, kontrol denklemlerini ve algoritmik sınır koşullarını tanımlar.

---

## 1. SUNGUR D Sistem Parametreleri ve Fiziksel Sınırlar

| Parametre | SUNGUR D Tasarım Değeri | TEKNOFEST 2027 İleri Kategori Limiti | İlgili Modül / Referans |
| :--- | :--- | :--- | :--- |
| **Toplam Kütle ($m$)** | **14.5 kg** | $\le 25\text{ kg}$ | Şasi & KTR Kütle Bütçesi |
| **Maksimum Boyut ($L \times W \times H$)** | **$78 \times 46 \times 34\text{ cm}$ ($\le 120\text{ cm}$)** | $\le 120\text{ cm}$ | Mekanik CAD Zarfı |
| **Basınç Dayanımı ($h_{\max}$)** | **20 m** deniz suyu ($\approx 3.02\text{ bar}$ mutlak) | $\ge 20\text{ m}$ (`max_depth_m = 20.0`) | `FailsafeSystem` |
| **Güç Kaynağı** | **4S 10000 mAh LiPo** ($14.8\text{–}16.8\text{ V DC}$) | $\le 50\text{ V DC}$ (`max_voltage_v = 50.0`) | `FailsafeSystem` (Eşik: $13.2\text{ V}$) |
| **Görev / Hazırlık Süresi** | **600 s** görev / **180 s** hazırlık | 10 dk görev / 3 dk hazırlık | `MissionPlanner` |

### 1.1. 20 m Derinlik Hidrostatik Basınç Hesabı
Deniz suyu yoğunluğu $\rho = 1025\text{ kg/m}^3$, yerçekimi ivmesi $g = 9.81\text{ m/s}^2$ ve deniz seviyesi atmosfer basıncı $P_0 = 101{,}325\text{ Pa}$ ($1.01325\text{ bar}$) kabul edildiğinde $h = 20\text{ m}$ derinlikteki mutlak basınç:

$$P(h) = P_0 + \rho g h$$

$$P(20\text{ m}) = 101{,}325 + (1025 \times 9.81 \times 20) = 101{,}325 + 201{,}105 = 302{,}430\text{ Pa} \approx 3.02\text{ bar}$$

Gösterge (manometrik) basınç $P_{\text{gauge}} = \rho g h \approx 2.01\text{ bar}$ olup tüm sızdırmazlık tüpü, O-ring kanalları ve penetratörler bu basınca karşı güvenlik katsayısıyla boyutlandırılmıştır.

---

## 2. Ayrık Zamanlı PID Kontrolcü (`PIDController` & `PIDTuner`)

**Kaynak Modül:** [`src/modules/pid_tuner.py`](../src/modules/pid_tuner.py)

SUNGUR D; **Oto İrtifa** (`altitude_pid`), **Oto Kerteriz** (`heading_pid`) ve **Oto Derinlik** (`depth_pid`) olmak üzere üç bağımsız ayrık zamanlı PID kontrol döngüsü çalıştırır.

### 2.1. Hata Hesabı ve `[-180°, 180°]` Açı Sarmalama (Angle Wrap)
Genel eksenler (irtifa, derinlik) için anlık hata:

$$e_k = r_k - y_k$$

**Oto Kerteriz** (`angle_wrap = True`) ekseninde $359^\circ \to 1^\circ$ geçişlerindeki süreksizliği önlemek için hata `normalize_angle_deg()` fonksiyonu ile $[-180^\circ, 180^\circ]$ aralığına sarılır:

$$e_{\psi,k} = \operatorname{wrap}_{[-180, 180]}(\psi_{\text{hedef}} - \psi_{\text{ölçüm}}) = \big((\psi_{\text{hedef}} - \psi_{\text{ölçüm}} + 180^\circ) \bmod 360^\circ\big) - 180^\circ$$

*(Pozitif sınır durumu için $e_{\psi,k} = -180^\circ$ ve ham fark $> 0$ ise $+180^\circ$ döndürülür.)*

### 2.2. Anti-Windup İntegral ve Sınırlı Çıkış Denklemi
$\Delta t > 0$ örnekleme adımında (`dt = 0.1 s` varsayılan):

$$I_k = \operatorname{clip}\!\left(I_{k-1} + e_k \Delta t,\; -I_{\max},\; +I_{\max}\right)$$

$$D_k = \begin{cases} 0, & k = 0 \text{ veya } \Delta t \le 0 \\ \dfrac{e_k - e_{k-1}}{\Delta t}, & \text{diğer durumlarda} \end{cases}$$

$$u_k = \operatorname{clip}\!\left(K_p e_k + K_i I_k + K_d D_k,\; u_{\min},\; u_{\max}\right)$$

Burada $u_{\min} = -1.0$, $u_{\max} = +1.0$ normalize itki komutudur.

### 2.3. Eksen Ölçeklemesi ve Dinamik Profiller
`PIDTuner` sınıfı çalışma anında üç profil arasında geçiş yapar. **Oto Kerteriz** ekseni derece biriminde çalıştığı için tüm kazançları $\alpha_{\text{heading}} = \frac{1}{30}$ katsayısı ile ölçeklenir ve $I_{\max} = 10.0$ kullanılır; **Oto İrtifa** ve **Oto Derinlik** metre biriminde çalışır ($I_{\max} = 1.0$):

| Profil | $K_p$ (İrtifa / Derinlik) | $K_i$ | $K_d$ | $K_p$ (Kerteriz, $\times 1/30$) | Kullanım Senaryosu |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **`STABLE`** | `0.80` | `0.05` | `0.15` | `0.0267` | Standart kıyı seyri ve kare içi arama |
| **`AGGRESSIVE`** | `1.20` | `0.10` | `0.20` | `0.0400` | Akıntı karşıtı hızlı intikal / rota düzeltme |
| **`PRECISION`** | `0.50` | `0.03` | `0.10` | `0.0167` | Deniz tabanı hedef hizalama ve yüzeye çıkış |

---

## 3. Sensör Füzyonu: `dt`-Duyarlı ve İnovasyon Kapılı Kalman Filtresi (`KalmanFilter`)

**Kaynak Modül:** [`src/modules/kalman_filter.py`](../src/modules/kalman_filter.py)

Deniz tabanı altimetresi (sonar) ve basınç derinlik sensöründeki akustik yansıma ve dalga kaynaklı ani sıçramaları (outlier) elemek için 1 boyutlu, zaman adımı duyarlı (`dt`-aware) ve inovasyon kapılı (innovation gating) Kalman filtresi uygulanır.

### 3.1. Tahmin (Prediction) Adımı
Zaman adımı $\Delta t \ge 0$ için durum tahmini ve kovaryans yayılımı:

$$\hat{x}_k^- = \hat{x}_{k-1}$$

$$P_k^- = P_{k-1} + Q \cdot \Delta t$$

Burada $Q \ge 0$ süreç gürültüsü varyans yoğunluğu (`process_variance`), $P_0 = 1.0$ başlangıç hata kovaryansıdır.

### 3.2. İnovasyon Kapılaması (Innovation Gating) ve Güncelleme
Yeni ölçüm $z_k$ geldiğinde inovasyon (artık):

$$\nu_k = z_k - \hat{x}_k^-$$

Eğer `max_innovation` ($\nu_{\max}$) tanımlıysa ve $|\nu_k| > \nu_{\max}$ ise ölçüm aykırı değer (spike) kabul edilerek reddedilir:

$$\text{Eğer } |\nu_k| > \nu_{\max} \implies \hat{x}_k = \hat{x}_k^-,\quad P_k = P_k^-$$

Aksi halde sıfıra bölme koruması ($P_k^- + R > 10^{-12}$) altında Kalman kazancı ve durum güncellemesi hesaplanır:

$$K_k = \frac{P_k^-}{P_k^- + R}$$

$$\hat{x}_k = \hat{x}_k^- + K_k \nu_k$$

$$P_k = (1 - K_k) P_k^-$$

### 3.3. `NavigationSystem` İçi Filtre Parametreleri
`NavigationSystem` içerisinde derinlik (`_depth_kf`) ve irtifa (`_altitude_kf`) kanalları için kullanılan sabitler:
- $Q = 10^{-3}$ (`process_variance`)
- $R = 5 \times 10^{-2}$ (`measurement_variance`)
- $\nu_{\max} = 3.0\text{ m}$ (`max_innovation`)

---

## 4. Navigasyon, Koordinat Dönüşümü ve Parakete Hesabı (`NavigationSystem`)

**Kaynak Modül:** [`src/modules/navigation.py`](../src/modules/navigation.py)

### 4.1. Yerel NED $\leftrightarrow$ WGS-84 Dönüşümü
Görev başlangıç orijini $(\phi_0, \lambda_0)$ (`origin_lat`, `origin_lon`) referans alınarak yerel NED $(x = \text{Kuzey [m]},\; y = \text{Doğu [m]})$ ile WGS-84 coğrafi koordinatları $(\phi, \lambda)$ arasındaki dönüşüm (`METERS_PER_DEGREE_LAT = 111320.0`):

$$M_{\text{lat}} = 111{,}320.0\text{ m/derece}, \qquad M_{\text{lon}}(\phi_0) = M_{\text{lat}} \cdot \max\!\big(|\cos(\phi_0)|,\; 10^{-6}\big)$$

- **NED $\to$ WGS-84 (`local_to_wgs84`):**

$$\phi = \phi_0 + \frac{x}{M_{\text{lat}}}, \qquad \lambda = \lambda_0 + \frac{y}{M_{\text{lon}}(\phi_0)}$$

- **WGS-84 $\to$ NED (`wgs84_to_local`):**

$$x = (\phi - \phi_0) \cdot M_{\text{lat}}, \qquad y = (\lambda - \lambda_0) \cdot M_{\text{lon}}(\phi_0)$$

### 4.2. Su Altı Parakete Hesabı (Dead Reckoning) ve GPS Füzyonu
Araç su altındayken (`gps_fix is None`), gövde eksenindeki hız bileşenleri $(v_x = \text{surge},\; v_y = \text{sway})$ ve kuzeyden saat yönünde ölçülen kerteriz açısı $\psi \in [0^\circ, 360^\circ)$ kullanılarak NED hızları ve konum güncellemesi hesaplanır:

$$\begin{bmatrix} v_N \\ v_E \end{bmatrix} = \begin{bmatrix} \cos\psi & -\sin\psi \\ \sin\psi & \cos\psi \end{bmatrix} \begin{bmatrix} v_x \\ v_y \end{bmatrix}$$

$$x_k = x_{k-1} + v_N \Delta t, \qquad y_k = y_{k-1} + v_E \Delta t, \qquad \|\vec{v}\| = \sqrt{v_x^2 + v_y^2}$$

Yüzeye çıkılarak geçerli bir GNSS kilidi (`gps_fix = (lat, lon)`) alındığında konum doğrudan `wgs84_to_local()` ile sıfırlanır ve parakete sürüklenmesi (drift) giderilir.

### 4.3. Varış Noktası Kabul Yarıçapı
Hakem tarafından çalışma zamanında enjekte edilen Varış Noktası $(x_t, y_t)$ için Öklid mesafesi (`is_within_radius`, varsayılan $R_{\text{kabul}} = 4.0\text{ m}$):

$$d = \sqrt{(x_t - x)^2 + (y_t - y)^2} \le 4.0\text{ m}$$

---

## 5. Aşağı Bakan Kamera İzdüşümü ve Kare Sınıflandırma (`VisionSystem`)

**Kaynak Modül:** [`src/modules/vision.py`](../src/modules/vision.py)

### 5.1. İğne Deliği (Pinhole) Piksel $\to$ Dünya NED İzdüşümü
Çözünürlüğü $W \times H = 640 \times 480\text{ piksel}$, görüş açıları $\text{FOV}_h = 70^\circ$ ve $\text{FOV}_v = 55^\circ$ olan aşağı bakan kamerada, güven skoru $\ge 0.65$ (`min_confidence`) olan en yüksek skorlu tespitin sınırlayıcı kutu merkezi $(u, v) = \left(\frac{x_1+x_2}{2}, \frac{y_1+y_2}{2}\right)$ alınır.

1. **Normalize Piksel Koordinatları** ($u$ sağa/sancağa, $v$ görüntüde aşağıya/kıça artar):

$$\tilde{u} = \frac{u - W/2}{W/2} \in [-1, 1], \qquad \tilde{v} = \frac{H/2 - v}{H/2} \in [-1, 1]$$

2. **Deniz Tabanı İrtifası ($h \ge 0$) İçin Kamera Ayak İzi Yarı Genişlikleri:**

$$w_{1/2} = h \tan\!\left(\frac{\text{FOV}_h}{2}\right), \qquad h_{1/2} = h \tan\!\left(\frac{\text{FOV}_v}{2}\right)$$

*(Örnek: $h = 1.5\text{ m}$ seyir irtifasında $w_{1/2} \approx 1.05\text{ m}$ ($2.10\text{ m}$ genişlik) ve $h_{1/2} \approx 0.78\text{ m}$ ($1.56\text{ m}$ uzunluk) görüş alanı elde edilir; bu değer $1.2\text{ m}$ tarama şeridi (`swath_m`) ile %43 yatay örtüşme sağlar.)*

3. **Gövde ve Dünya NED Koordinatları:**

$$b_{\text{fwd}} = \tilde{v} \cdot h_{1/2}, \qquad b_{\text{right}} = \tilde{u} \cdot w_{1/2}$$

$$\Delta x_N = b_{\text{fwd}} \cos\psi - b_{\text{right}} \sin\psi, \qquad \Delta y_E = b_{\text{fwd}} \sin\psi + b_{\text{right}} \cos\psi$$

$$(x_w, y_w) = (x_{\text{araç}} + \Delta x_N,\; y_{\text{araç}} + \Delta y_E)$$

Dünya NED konumundan WGS-84 coğrafi koordinata dönüşüm $R_E = 6{,}378{,}137\text{ m}$ Dünya yarıçapı ile hesaplanır:

$$\text{lat}_w = \phi_0 + \frac{x_w}{R_E}\frac{180^\circ}{\pi}, \qquad \text{lon}_w = \lambda_0 + \frac{y_w}{R_E \cos(\phi_0)}\frac{180^\circ}{\pi}$$

### 5.2. Sınırlar Dahil $4 \times 4\text{ m}$ Kare Sınıflandırması (Madde 7.3.1)
TEKNOFEST 2027 Madde 7.3.1 gereğince kare sınır çizgisi üzerindeki hedefler ilgili kareye dahil sayılır. Merkezi $(c_x, c_y)$ ve kenar uzunluğu $s = 4.0\text{ m}$ olan bir kare için (`classify_square`):

$$(x_w, y_w) \in \text{Kare}_i \iff |x_w - c_x| \le \frac{s}{2} \;\land\; |y_w - c_y| \le \frac{s}{2}$$

Hiçbir tanımlı kareye düşmeyen hedefler `OUT_OF_BOUNDS` olarak etiketlenir.

---

## 6. Coğrafi Çitli Rota Planlama ve Alan Taraması (`PathPlanner` & `FieldBounds`)

**Kaynak Modül:** [`src/modules/path_planner.py`](../src/modules/path_planner.py)

### 6.1. Seperatör Tamponlu Coğrafi Çit (Geofence Clamping)
Saha sınırları $[x_{\min}, x_{\max}] \times [y_{\min}, y_{\max}]$ ve içe doğru seperatör emniyet payı $m = 1.0\text{ m}$ (`separator_margin_m`) için güvenli işletim zarfı:

$$x_{\text{safe}} = \operatorname{clip}(x,\; x_{\min} + m,\; x_{\max} - m), \qquad y_{\text{safe}} = \operatorname{clip}(y,\; y_{\min} + m,\; y_{\max} - m)$$

Üretilen tüm rota noktaları `FieldBounds.clamp()` fonksiyonundan geçirilerek aracın saha sınır şeritlerine teması engellenir.

### 6.2. Kuadratik Bezier İntikal Eğrisi (`generate_smooth_path`)
Başlangıç $P_0$, kontrol noktası $P_1$ (verilmezse tam orta nokta $\frac{P_0 + P_2}{2}$) ve bitiş $P_2$ noktaları arasında $N$ adımda ($t_i = i/N$, $i = 0, \dots, N$):

$$B(t) = (1-t)^2 P_0 + 2(1-t)t P_1 + t^2 P_2, \quad t \in [0, 1]$$

Her ara nokta $(B_x(t_i), B_y(t_i))$ coğrafi çit içine kırpılarak (`clamp`) döndürülür.

### 6.3. Çim Biçme Makinesi (Boustrophedon / Lawnmower) Kare Taraması
Merkezi $(c_x, c_y)$, kenarı $s = 4.0\text{ m}$, şerit aralığı $\Delta y_{\text{swath}} = 1.2\text{ m}$ ve hedef irtifası $h = 1.5\text{ m}$ olan kare alanı için tarama şeritleri $y_j \in \{y_{\min}, y_{\min}+\Delta y, \dots, y_{\max}\}$ üretilir:

$$\text{Şerit } j \text{ yönü} = \begin{cases} (x_{\min}, y_j) \to (x_{\max}, y_j), & j \text{ çift} \\ (x_{\max}, y_j) \to (x_{\min}, y_j), & j \text{ tek} \end{cases}$$

### 6.4. Hidrodinamik İvme Sınırlı Hız Geçişi (`get_hydrodynamic_velocity`)
Ani itki sıçramalarını ve kablo/gövde salınımını önlemek için hız değişimi $a_{\max} = 1.0\text{ m/s}^2$ ile sınırlandırılır:

$$v_k = v_{k-1} + \operatorname{clip}\!\left(v_{\text{hedef}} - v_{k-1},\; -a_{\max}\Delta t,\; +a_{\max}\Delta t\right)$$

---

> [!NOTE]
> Bu dokümandaki tüm denklem, sabit ve eşik değerleri `src/modules/` altındaki Python kaynak kodu ile birebir senkronizedir ve **TEKNOFEST 2027 İleri Kategori** KTR/ÖTR değerlendirmeleri için referans niteliğindedir.
