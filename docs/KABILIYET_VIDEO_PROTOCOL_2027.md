# 🎬 SUNGUR D — TEKNOFEST 2027 Kabiliyet Videosu Çekim Protokolü (Madde 2.4.3.1)

> [!CAUTION]
> **KESİN KURALLAR VE ELENME KOŞULLARI (Madde 2.4.3.1):**
> - **Teslim Tarihi:** **31 Mayıs 2027, Saat 17:00** (KYS üzerinden **YouTube Liste Dışı / Unlisted** bağlantı).
> - **Maksimum Süre:** **≤ 5 dakika (05:00)** — 5:01 dahi kural ihlalidir! Hedef çekim süresi: **04:50 – 04:55**.
> - **TEK ÇEKİM (UNCUT):** Video baştan sona **kesintisiz tek çekim** olmalıdır. **Kesme (cut), hızlandırma (speed-up / timelapse), görsel efekt, geçiş animasyonu veya sonradan montaj KESİNLİKLE YASAKTIR.**
> - **Bölünmüş Ekran (Split-Screen) Kuralı:** Komuta Kontrol (K-K) ekranı (`src/dashboard.py`) ile havuz/su altı görüntüsü **sonradan kurguyla değil**, çekim anında **OBS Studio** üzerinden tek bir canlı kayıt akışı olarak (ör. sol: canlı kamera, sağ: canlı K-K penceresi) **gerçek zamanlı ve kesintisiz** kaydedilmelidir.

---

## 1. Dakika-Dakika Kesintisiz Çekim Zaman Çizelgesi (0:00 – 5:00)

```
0:00──0:10 ──► 0:10──────────────2:30 ──► 2:30────────3:30 ──► 3:30────────────4:55 ──► 5:00
  [Kimlik]      [Sızdırmazlık ≥2 dk]       [Hareket + Oto]      [İleri Otonom Görev]    [DUR]
  (10 sn)            (140 sn)                  (60 sn)                (85 sn)          (5 sn pay)
```

| Zaman Aralığı | Süre | Aşama | Zorunlu Kanıt ve Kamera/Ekran Aksiyonu |
| :---: | :---: | :--- | :--- |
| **0:00 – 0:10** | 10 sn | **Kimlik Kartı (Slate)** | Kameraya net okunur fiziksel tabela tutulur: **Takım Adı (SUNGUR D)**, **Takım ID**, **Çekim Tarihi (GG.AA.2027)**. Arka planda SUNGUR D havuz kenarında ve canlı kronometre görünür. |
| **0:10 – 0:15** | 5 sn | **Güç Açma & Suya İndirme** | Manyetik E-Stop devrede (araç **AÇIK / POWERED ON**), gövde durum LED'leri yanıyor ve K-K ekranında canlı telemetri akıyor. Araç suya tamamen daldırılır. |
| **0:15 – 2:20** | **125 sn** *(≥2 dk + 5 sn pay)* | **Sızdırmazlık Testi (Su Altında)** | SUNGUR D **tamamen su altında** ve **gücü açık** olarak kesintisiz en az **2 tam dakika** (hedef: 2 dk 05 sn) bekletilir. Kamera araçtan ayrılmaz; kronometre ve su altındaki aktif LED'ler/telemetri görünür. |
| **2:20 – 2:30** | 10 sn | **Sudan Çıkarma & Tüp Açma** | Araç sudan çıkarılır, dış yüzey hızla silinir ve **kamera kesilmeden** ana elektronik bölmesi açılır. İçerinin **tamamen kuru** olduğu (kuru peçete / nem indikatör kağıdı ile) kameraya yakın plandan kanıtlanır; kapak tekrar kilitlenir. *(Not: Hızlı açılır-kapanır kelepçe/flanş provası şarttır!)* |
| **2:30 – 3:05** | 35 sn | **6-Eksen Hareket Kabiliyeti** | Araç suya bırakılır. **Canlı split-screen** aktifken sırasıyla net ve belirgin manevralar yapılır: **İleri → Geri → Sola (Sway) → Sağa (Sway) → Dalış (Dive) → Yüzeye Çıkış (Surface) → Kendi Etrafında Dönüş (Yaw Sağ/Sol)**. |
| **3:05 – 3:30** | 25 sn | **Oto İrtifa & Oto Kerteriz** | **Canlı split-screen** üzerinde `src/dashboard.py` ekranında **Oto İrtifa** (`1.5 m` hedef) ve **Oto Kerteriz** (`0°` hedef) modları aktif gösterilir. Araç bozucu etki (hafif itme/döndürme veya akıntı) altında irtifasını ve kerterizini otonom korur; K-K grafiğinde hedefe dönüş canlı izlenir. |
| **3:30 – 4:20** | 50 sn | **İleri Kategori: ≥2 Waypoint Otonom Rota** | K-K yazılımında planlanan **en az 2 ara noktalı (≥2 waypoint)** rota otonom olarak başlatılır (`telemetry_only` / manuel müdahale yok). Split-screen'de hem aracın havuzda sırayla WP1 → WP2 noktalarına ilerleyişi hem de harita üzerindeki canlı izi gösterilir. |
| **4:20 – 4:55** | 35 sn | **Otomatik Kamera Nesne Tespiti** | Otonom seyir sırasında havuz tabanına/hedef noktasına yerleştirilen nesne alt/ön kamera tarafından **otomatik tespit edilir**. K-K ekranında canlı kamera görüntüsü üzerinde **tespit kutusu (bounding box), sınıf etiketi, güven skoru ve hesaplanan hedef koordinatı** net biçimde gösterilir. |
| **4:55 – 5:00** | ≤5 sn | **Kapanış ve Kaydı Durdurma** | Araç güvenli yüzeye çıkar / görev tamamlandı bildirimi K-K ekranında görülür. Kayıt **04:55 – 04:58** aralığında kesin olarak durdurulur. |

> [!IMPORTANT]
> **Sızdırmazlık Bölümünde Zaman Yönetimi (0:10 – 2:30):**
> Ana elektronik tüpünü 10 saniyede açıp içini göstermek ve tekrar kapatmak mekanik olarak riskli olabilir. Bu nedenle:
> 1. Hızlı açılır mandallı/kelepçeli sızdırmazlık kapağı veya şeffaf akrilik tüp + hızlı açılan arka flanş kullanın.
> 2. Alternatif zamanlama: **0:10** suya giriş → **2:15** sudan çıkış (**2 dk 05 sn** tam dalış) → **2:15–2:35** (20 sn) tüp açma, kuru peçete testi ve kapatma → hareket bölümü **2:35–3:30** (55 sn). Bu ayarlama toplam 5:00 sınırını ve ≥2 dk kuralını güvenle korur.

---

## 2. Canlı Bölünmüş Ekran (Split-Screen) Kayıt Mimarisi (Montajsız)

Kesme veya kurgu yasağını ihlal etmeden split-screen göstermek için **donanım/OBS canlı kaydı** kullanılır:

```
┌─────────────────────────────────────────────────────────────────────────┐
│                    OBS STUDIO — 1920×1080 @ 30 FPS (TEK KAYIT)          │
├─────────────────────────────────────┬───────────────────────────────────┤
│                                     │  SUNGUR D K-K EKRANI              │
│   CANLI KAMERA AKISI                │  (`python src/dashboard.py`)      │
│   (Havuz / Su Altı Görüntüsü)       │  • Canlı Harita & ≥2 Waypoint     │
│                                     │  • Oto İrtifa / Oto Kerteriz HUD  │
│   • Fiziksel Kimlik Kartı           │  • Pil, Derinlik, İrtifa, Yaw     │
│   • Araç LED & Sızdırmazlık         │  • Otomatik Nesne Tespit Kutusu   │
│   • 6-Eksen Manevra                 │  • Canlı Saat / Kronometre        │
└─────────────────────────────────────┴───────────────────────────────────┘
```

- **Kural:** OBS kaydı `0:00`'da başlar ve `4:55`'te durur. Kayıt bittikten sonra çıkan `.mp4` dosyası **hiçbir video düzenleme programında (Premiere, CapCut, DaVinci vb.) açılmadan doğrudan YouTube'a yüklenir.**
- **Ses:** Ortam sesi doğal bırakılır (müzik eklenmez); komut/aşama geçişlerini operatör sesli olarak duyurabilir ("Sızdırmazlık testi başlıyor, araç güç açık suya indiriliyor...").

---

## 3. Çekim Öncesi Hazırlık Kontrol Listesi (Pre-Shoot Checklist)

### A. Mekanik ve Sızdırmazlık
- [ ] Ana elektronik tüp O-ringleri temizlendi ve silikon gresle yağlandı.
- [ ] Çekimden 1 saat önce `-0.5 bar` vakum testi yapıldı, basınç kaybı yok.
- [ ] Hızlı açılır-kapanır tüp kapağı ile **≤15 saniyede** açma-gösterme-kapatma provası yapıldı.
- [ ] Tüp içine **kuru beyaz peçete** veya **suya duyarlı nem indikatör şeridi** yerleştirildi.
- [ ] Havuz kenarında kurulama havlusu hazır (tüpü açarken dışarıdan içeri su damlamasını önlemek için).

### B. Aviyonik, Güç ve K-K Yazılımı
- [ ] 4S LiPo batarya tam şarjlı (`16.8 V DC`), yedek dolu batarya kenarda hazır.
- [ ] Manyetik E-Stop sorunsuz çalışıyor ve araç açıkken dışarıdan net görünen durum LED'i yanıyor.
- [ ] `src/dashboard.py` yerel bilgisayarda çalışıyor, **gerçek telemetri modu** aktif (**SIMULATION BANNER KAPALI!**).
- [ ] K-K ekranında **Oto İrtifa**, **Oto Kerteriz**, **≥2 Waypoint otonom rota** ve **otomatik kamera nesne tespiti** kutusu 1080p ekranda rahatça okunacak yazı boyutunda.
- [ ] ≥50 m telemetri tether'i düğümsüz ve gerginlik yapmayacak şekilde serildi.

### C. Kamera, OBS ve Çevre
- [ ] Fiziksel kimlik tabelası (Takım Adı, Takım ID, Tarih) büyük, yüksek kontrastlı ve su geçirmez dosyada hazır.
- [ ] Havuz suyu berrak, tabanda hedef nesne (yüksek kontrastlı yarışma benzeri hedef) yerleştirildi.
- [ ] OBS Studio tek sahne (Sol: Canlı Kamera, Sağ: `src/dashboard.py`), `1920×1080`, `30 fps`, bitrate `6000–8000 kbps`.
- [ ] Kamera bataryaları ve kayıt bilgisayarı %100 şarjda / prize bağlı; depolamada ≥10 GB boş alan var.
- [ ] En az **3 tam zamanlı prova** yapıldı; ortalama süre **04:45 – 04:55** aralığında doğrulandı.

---

## 4. Takım Rol Dağılımı (Çekim Günü)

| Rol | Görev |
| :--- | :--- |
| **Kameraman** | Kesintisiz çerçeve takibi (slate → suya giriş → su altı → tüp açma → manevralar → otonom görev). Araç hiçbir an kadrajdan çıkmaz. |
| **Havuz / Mekanik Operatörü** | Aracı suya indirir, 2:15'te çıkarır, dışını hızla kurular, tüpü açıp kuru olduğunu kanıtlar ve kapatarak tekrar suya bırakır. |
| **K-K / Yazılım Operatörü** | `src/dashboard.py` ve OBS kaydını başlatır/durdurur; Oto İrtifa, Oto Kerteriz ve ≥2 Waypoint otonom görevi tetikler. |
| **Zaman Tutucu (Yönetmen)** | Sesli geri sayım ve aşama komutları verir (`0:10`, `2:15`, `2:35`, `3:30`, `4:50`). |

---

## 5. Sık Yapılan Elenme Hataları (Kaçınılması Gerekenler)

| # | Kritik Hata | Sonuç | SUNGUR D Önlemi |
| :-: | :--- | :---: | :--- |
| 1 | Video süresinin **05:00**'ı aşması (05:01 bile) | **Elenme / Puan Kaybı** | 04:55'te zorunlu durdurma, 5 sn tampon |
| 2 | Kesme (cut), hızlandırma (2×) veya montaj efekti | **Doğrudan Elenme** | Tek parça OBS canlı kaydı, sıfır kurgu |
| 3 | Su altı bekleme süresinin **2:00**'dan kısa olması (ör. 1:58) | **Başarısız** | 2 dk 05 sn (125 sn) hedef süre |
| 4 | Sızdırmazlık testinde aracın **kapalı (power OFF)** olması | **Başarısız** | Su altında yanan LED + K-K'da canlı telemetri |
| 5 | Sudan çıkarıldıktan sonra elektronik bölmesinin açılmaması | **Başarısız** | Kamera kesilmeden tüp açılır, kuru peçete gösterilir |
| 6 | Oto İrtifa / Kerteriz'in K-K ekranında kanıtlanmaması | **Puan Kaybı** | Canlı OBS split-screen ile eş zamanlı HUD |
| 7 | K-K ekranında "SIMULATION MODE" bandının açık unutulması | **Güvenilirlik Kaybı** | Pre-shoot kontrol listesinde gerçek donanım kilidi |
| 8 | YouTube gizlilik ayarının **"Gizli (Private)"** yapılması | **İzlenemez / Elenme** | Yalnızca **"Liste Dışı (Unlisted)"** seçilir ve gizli sekmede test edilir |
| 9 | KYS linkinin 31 Mayıs 2027 17:00 sonrası yüklenmesi | **Elenme** | En geç **29 Mayıs 2027**'de yükleme ve link doğrulama |
