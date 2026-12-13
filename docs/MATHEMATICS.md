# 📐 SUNGUR D — TEKNOFEST 2027 İleri Kategori: Fiziksel, Hidrodinamik ve Güç Hesaplamaları (KTR)

Bu doküman, **SUNGUR D** otonom su altı aracının **Kritik Tasarım Raporu (KTR)** kapsamında yapılan somut hidrostatik kararlılık, hidrodinamik sürüklenme, 6× T200 itici tahsis matrisi ve 10 dakikalık yarışma enerji bütçesi mühendislik hesaplarını içerir.

---

## 1. Temel Tasarım ve Çevresel Sabitler

| Parametre | Sembol | Değer | Açıklama / Şartname Limiti |
| :--- | :---: | :--- | :--- |
| Araç Toplam Kütlesi | $m$ | **$14.5\text{ kg}$** | TEKNOFEST 2027 İleri Kategori limiti $\le 25\text{ kg}$ |
| Ağırlık Kuvveti | $W = mg$ | **$142.25\text{ N}$** | $g = 9.81\text{ m/s}^2$ |
| Maksimum Dış Boyut | $L \times W \times H$ | **$78 \times 46 \times 34\text{ cm}$** | Şartname limiti $\le 120\text{ cm}$ |
| Deniz Suyu Yoğunluğu | $\rho$ | **$1025\text{ kg/m}^3$** | Kıyı / açık deniz operasyonu |
| Tasarım Derinliği | $h_{\max}$ | **$20\text{ m}$** | $P = P_0 + \rho g h \approx 3.02\text{ bar}$ mutlak |
| Seyir Hızı (Cruise) | $v_{\text{cruise}}$ | **$0.8\text{ m/s}$** | Nominal otonom intikal ve tarama hızı |
| Batarya Paketi | — | **4S 10000 mAh LiPo** | $14.8\text{ V}$ nominal ($16.8\text{ V}$ maks., $\le 50\text{ V DC}$) |

---

## 2. Kaldırma Kuvveti ve Metasentrik Kararlılık ($CB > CG$)

### 2.1. Arşimet Kaldırma Kuvveti ve Pozitif Yüzerlik Payı
Elektrik kesintisi, acil durdurma (E-Stop) veya yazılım hatası durumunda aracın pasif olarak yüzeye çıkabilmesi için SUNGUR D hafif **pozitif yüzer** ($+0.30\text{ kgf} \approx +2.94\text{ N}$) olacak şekilde trim edilmiştir.

$$F_B = \rho \cdot g \cdot V_{\text{total}}$$

- **Ağırlık:** $W = 14.5 \times 9.81 = 142.25\text{ N}$
- **Hedeflenen Kaldırma Kuvveti:** $F_B = W + \Delta F_B = 142.25 + 2.94 = 145.19\text{ N}$
- **Gerekli Toplam Deplasman Hacmi:**

$$V_{\text{total}} = \frac{F_B}{\rho g} = \frac{145.19}{1025 \times 9.81} \approx 0.01444\text{ m}^3 = 14.44\text{ L}$$

Pozitif yüzerlik payı, 2 dikey T200 iticinin toplam $\approx 70\text{ N}$ dikey itki kapasitesinin yalnızca $\%4.2$'sini tüketirken, enerji kesildiğinde aracın kendiliğinden yüzeye yükselmesini garanti eder.

### 2.2. Metasentrik Yükseklik ve Doğrultucu Moment
Ağır bileşenlerin (4S 10000 mAh LiPo batarya tüpü ve paslanmaz trim ağırlıkları) alt gövdeye, yüzdürücü sentaktik köpük blokları ile ana elektronik tüpünün üst gövdeye yerleştirilmesi sayesinde **Yüzerlik Merkezi ($CB$)** daima **Ağırlık Merkezinin ($CG$)** üzerinde konumlanır ($z_{CB} > z_{CG}$).

- **Metasentrik Dikey Mesafe ($BG$):**

$$BG = z_{CB} - z_{CG} = +45\text{ mm} = +0.045\text{ m} > 0$$

- **Yalpa / Yunuslama Doğrultucu Momenti ($M_R$):**

$$M_R(\theta) = (z_{CB} - z_{CG}) \cdot F_B \cdot \sin\theta$$

Örneğin $\theta = 15^\circ$ yatma açısında pasif doğrultucu moment:

$$M_R(15^\circ) = 0.045 \times 145.19 \times \sin(15^\circ) \approx 1.69\text{ N}\cdot\text{m}$$

Bu pasif kararlılık sayesinde SUNGUR D, yalpa (roll) ve yunuslama (pitch) eksenlerinde ekstra itici gücü harcamadan doğal olarak yatay dengede kalır ve aşağı bakan kameranın izdüşüm doğruluğu korunur.

---

## 3. Hidrodinamik Sürüklenme Kuvveti ($F_D$) — $0.8\text{ m/s}$ Seyir Analizi

Aracın su içindeki doğrusal hareket direnci:

$$F_D = \frac{1}{2} \rho C_D A v^2$$

**SUNGUR D Ön (İleri) Kesit Parametreleri:**
- Deniz suyu yoğunluğu: $\rho = 1025\text{ kg/m}^3$
- Hidrodinamik kaportalı şasi sürüklenme katsayısı: $C_D = 0.55$
- İleri yön projeksiyon kesit alanı: $A_{\text{front}} = 0.14\text{ m}^2$

### 3.1. $0.8\text{ m/s}$ Nominal Seyir Hızında Sürüklenme ve Güç

$$F_D(0.8\text{ m/s}) = \frac{1}{2} \times 1025 \times 0.55 \times 0.14 \times (0.8)^2 = 39.4625 \times 0.64 \approx 25.26\text{ N}$$

Mekanik hidrodinamik sürüklenme gücü:

$$P_{\text{hydro}}(0.8\text{ m/s}) = F_D \cdot v = 25.26 \times 0.8 \approx 20.21\text{ W}$$

### 3.2. Hız Profiline Göre Sürüklenme Tablosu

| Hareket Modu | Hız $v$ (m/s) | Sürüklenme $F_D$ (N) | Hidrodinamik Güç $P_{\text{hydro}}$ (W) | Yatay İtki Marjı ($99\text{ N}$ maks.) |
| :--- | :---: | :---: | :---: | :---: |
| **Hassas Kare Tarama (`PRECISION`)** | $0.40$ | $6.31$ | $2.53$ | $15.7\times$ |
| **Nominal Seyir (`STABLE`)** | **$0.80$** | **$25.26$** | **$20.21$** | **$3.9\times$** |
| **Akıntı Karşıtı Hızlı İntikal (`AGGRESSIVE`)** | $1.20$ | $56.83$ | $68.19$ | $1.7\times$ |

---

## 4. 6× T200 İtici Konfigürasyonu ve Tahsis Matrisi (Thruster Allocation Matrix)

SUNGUR D, **4 adet vektörel yatay** ($\alpha = 45^\circ$ açılı: $T_1, T_2, T_3, T_4$) ve **2 adet dikey** ($T_5, T_6$) olmak üzere toplam **6 adet BlueRobotics T200** itici ile tahrik edilir.

- **Yatay İtici Moment Kolu (Kerteriz / Yaw):** $r_{\psi} = \sqrt{l_x^2 + l_y^2}\sin(45^\circ) \approx 0.24\text{ m}$ ($l_x = 0.22\text{ m},\; l_y = 0.16\text{ m}$ konumlarında, $\cos 45^\circ = \sin 45^\circ = \frac{\sqrt{2}}{2} \approx 0.7071$)
- **Dikey İtici Yanal Moment Kolu (Yalpa / Roll):** $l_{y,v} = 0.16\text{ m}$

### 4.1. Kuvvet / Moment Tahsis Denklemi
Kontrol edilen 4 ana serbestlik derecesi (Surge $F_x$, Sway $F_y$, Heave $F_z$, Yaw $\tau_z$) için itici kuvvet vektörü $\mathbf{f} = [T_1, T_2, T_3, T_4, T_5, T_6]^T$ ile gövde kuvvet/moment vektörü $\boldsymbol{\tau} = [F_x, F_y, F_z, \tau_z]^T$ arasındaki ilişki:

$$\boldsymbol{\tau} = B \cdot \mathbf{f}$$

$$B = \begin{bmatrix}
\cos 45^\circ & \cos 45^\circ & \cos 45^\circ & \cos 45^\circ & 0 & 0 \\
\sin 45^\circ & -\sin 45^\circ & -\sin 45^\circ & \sin 45^\circ & 0 & 0 \\
0 & 0 & 0 & 0 & 1 & 1 \\
r_{\psi} & -r_{\psi} & r_{\psi} & -r_{\psi} & 0 & 0
\end{bmatrix}
=
\begin{bmatrix}
0.7071 & 0.7071 & 0.7071 & 0.7071 & 0 & 0 \\
0.7071 & -0.7071 & -0.7071 & 0.7071 & 0 & 0 \\
0 & 0 & 0 & 0 & 1.0 & 1.0 \\
0.24 & -0.24 & 0.24 & -0.24 & 0 & 0
\end{bmatrix}$$

*(Burada $T_1$: Ön-Sol, $T_2$: Ön-Sağ, $T_3$: Arka-Sol, $T_4$: Arka-Sağ vektörel yatay iticiler; $T_5$: Sol-Dikey, $T_6$: Sağ-Dikey iticilerdir.)*

### 4.2. Ters Tahsis (Moore-Penrose Sözde Tersi)
PID kontrolcülerden gelen istenen kuvvet/moment vektörü $\boldsymbol{\tau}_{\text{cmd}}$, en düşük toplam enerji normunu ($\min \|\mathbf{f}\|_2^2$) sağlayan Moore-Penrose sözde tersi ile her bir iticiye dağıtılır:

$$\mathbf{f}_{\text{cmd}} = B^+ \boldsymbol{\tau}_{\text{cmd}}, \qquad B^+ = B^T (B B^T)^{-1}$$

### 4.3. İtki Kapasitesi Doğrulaması ($14.8\text{ V}$ Nominal)
Her bir T200 itici $14.8\text{ V}$ gerilimde ileri yönde yaklaşık $35\text{ N}$ ($\approx 3.57\text{ kgf}$) itki üretir:
- **Maksimum İleri (Surge) İtki:** $F_{x,\max} = 4 \times 35 \times 0.7071 \approx 99.0\text{ N}$ ($0.8\text{ m/s}$ sürüklenme kuvvetinin $3.9\times$ katı).
- **Maksimum Dikey (Heave) İtki:** $F_{z,\max} = 2 \times 35 = 70.0\text{ N}$ (pozitif yüzerliği yenmek için yalnızca $2.94\text{ N}$ gereklidir).

---

## 5. 10 Dakikalık Yarışma + Emniyet Marjı Enerji Bütçesi (Wh)

### 5.1. Batarya Kapasitesi
- **Paket:** 4S 10000 mAh LiPo ($14.8\text{ V}$ nominal, $16.8\text{ V}$ tam şarj, $13.2\text{ V}$ `FailsafeSystem.LOW_BATTERY_VOLTAGE_V` kesme eşiği)
- **Nominal Toplam Enerji:**

$$E_{\text{nom}} = V_{\text{nom}} \times C = 14.8\text{ V} \times 10.0\text{ Ah} = 148.0\text{ Wh}$$

- **Kullanılabilir Enerji (%80 DoD — $13.2\text{ V}$ eşiğine kadar):**

$$E_{\text{usable}} = 148.0 \times 0.80 = 118.4\text{ Wh}$$

### 5.2. Alt Sistem Güç Tüketim Tablosu (Nominal Görev Yükü)

| Alt Sistem | Ortalama Güç (W) | Tepe Güç (W) | Açıklama |
| :--- | :---: | :---: | :--- |
| **6× T200 İtici + ESC Grubu** | $180\text{ W}$ | $420\text{ W}$ | $0.8\text{ m/s}$ seyir + kare içi tarama + irtifa tutma |
| **Görev Bilgisayarı (T3 Gemstone O1 / Edge AI) + Uçuş Kontrolcü** | $25\text{ W}$ | $38\text{ W}$ | CV çıkarımı, PID, Kalman, `.jsonl` kayıt |
| **Sensör Paketi (Altimetre, IMU/Mag, GNSS, Derinlik, Sızıntı)** | $10\text{ W}$ | $12\text{ W}$ | Sürekli örnekleme ($10\text{–}50\text{ Hz}$) |
| **Aşağı Bakan Kamera + Su Altı LED Aydınlatma** | $20\text{ W}$ | $30\text{ W}$ | `VisionSystem` PWM kontrollü aydınlatma |
| **Telemetri Dönüştürücü ($\ge 50\text{ m}$ Tether) + DC-DC Kayıpları** | $25\text{ W}$ | $35\text{ W}$ | %90 dönüştürücü verimi ve hat kayıpları |
| **TOPLAM GÖREV GÜCÜ ($P_{\text{avg}}$)** | **$260\text{ W}$** | **$535\text{ W}$** | Sürekli akım $\approx 17.6\text{ A}$ ($1.76\text{ C}$) |

### 5.3. Görev Profili Enerji Tüketimi ve Marj Hesabı

| Operasyon Fazı | Süre | Ortalama Güç (W) | Tüketilen Enerji (Wh) |
| :--- | :---: | :---: | :---: |
| **3 Dakikalık Yarışma Öncesi Hazırlık (`PREP`)** | $3\text{ dk}$ ($0.050\text{ h}$) | $45\text{ W}$ | $2.25\text{ Wh}$ |
| **10 Dakikalık Tam Otonom Yarışma (`AUTONOMOUS`)** | $10\text{ dk}$ ($0.167\text{ h}$) | $260\text{ W}$ | $43.33\text{ Wh}$ |
| **2 Dakikalık Su Altı Enerjili Test / Kurtarma Marjı** | $2\text{ dk}$ ($0.033\text{ h}$) | $120\text{ W}$ | $4.00\text{ Wh}$ |
| **Ara Toplam (Nominal Görev + Hazırlık + Test)** | **$15\text{ dk}$** | — | **$49.58\text{ Wh}$** |
| **%50 Kıyı Akıntısı & Emniyet Marjı ($\times 1.5$)** | — | — | **$74.37\text{ Wh}$** |

### 5.4. Enerji Yeterlilik Sonucu
- **Kalan Kullanılabilir Yedek Enerji:** $118.40 - 74.37 = 44.03\text{ Wh}$ (**%37.2 ek rezerv**)
- **Toplam Sürekli Görev Dayanımı ($260\text{ W}$ yükte):**

$$t_{\text{endurance}} = \frac{E_{\text{usable}}}{P_{\text{avg}}} = \frac{118.4\text{ Wh}}{260\text{ W}} \approx 0.455\text{ saat} \approx 27.3\text{ dakika}$$

SUNGUR D, 10 dakikalık TEKNOFEST 2027 İleri Kategori görevini %50 akıntı/manevra marjı ile dahi tek 4S 10000 mAh batarya paketiyle güvenli şekilde ($> 2.7\times$ görev süresi kapasitesi) tamamlamaktadır.
