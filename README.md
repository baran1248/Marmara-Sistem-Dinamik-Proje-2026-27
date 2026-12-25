# ME3021 Sistem Dinamiği — Analog Pozisyon Servo (2026-27)

Marmara Üniversitesi **ME3021 Sistem Dinamiği** dersi kapsamında hazırlanan analog **P / PD Pozisyon Servo** donanım kurulumu, **3D interaktif görselleştirme** ve **kumpas doğrulamalı 3D baskı** dosyaları.

### Canlı 3D İnteraktif Servo & Breadboard Rehberi
Hiçbir şey indirmeden tarayıcıdan doğrudan açıp 360° döndür, istediğin parçaya tıkla, kumpas ölçülerini ve delik bağlantılarını gör, `+90°` basamak yanıtını canlı osiloskopta izle:

> **[3D İnteraktif Rehberi Aç (GitHub Pages)](https://baran1248.github.io/Marmara-Sistem-Dinamik-Proje-2026-27/)**

### Canlı Malzeme Bulucu & Alternatif Parça Optimizatörü
5 Türk elektronik mağazasını (**Robotistan, Direnc.net, Motorobit, Robolink Market, Arkotek Elektronik**) canlı tarayıp **kargo dahil en uygun fiyatlı** sepeti bulan, stokta olmayan veya pahalı parçaların yerine **uyumlu alternatifleri** önerip breadboard'da nasıl takılacağını gösteren web aracı:

> **[Canlı Malzeme Bulucuyu Aç (GitHub Pages)](https://baran1248.github.io/Marmara-Sistem-Dinamik-Proje-2026-27/malzeme-bulucu/)** · [Güncel Stok Raporu (.md)](malzeme-bulucu/RAPOR_CANLI_STOK.md)

Yerelde canlı yenilemek için:
```bash
python malzeme-bulucu/scraper/fetch_prices.py
```

---

### Dosya İçeriği

| Dosya / Klasör | Açıklama |
| :--- | :--- |
| **[index.html](index.html)** | Canlı 3D İnteraktif Servo & Breadboard Rehberi (GitHub Pages ana sayfası) |
| **[malzeme-bulucu/](malzeme-bulucu/)** | Canlı Malzeme Bulucu & Alternatif Parça Optimizatörü (Web UI + Python scraper + GitHub Actions günlük güncelleme) |
| **[ME3021_LEGO_Kurulum_Kilavuzu.pdf](ME3021_LEGO_Kurulum_Kilavuzu.pdf)** | 10 sayfalık renkli, adım adım, delik-delik LEGO tarzı kurulum kılavuzu (PDF) |
| **[Hardware_BOM_and_Breadboard_Guide.md](Hardware_BOM_and_Breadboard_Guide.md)** | Malzeme listesi (BOM), pin haritaları, güvenlik kontrol listesi ve lab test adımları |
| **[3D_Baski_STL/servo_print_plate_all.stl](3D_Baski_STL/servo_print_plate_all.stl)** | %100 desteksiz PLA baskı için tek plaka tüm parçalar (kumpas doğrulamalı) |
| **[3D_Kaynak_SCAD/servo_mount_assembly.scad](3D_Kaynak_SCAD/servo_mount_assembly.scad)** | Parametrik OpenSCAD kaynak dosyası |

---

### Donanım Özeti
- **Kontrol Katı:** `1× TL082CN` (DIP-8 çift op-amp) + `1× BD139` (NPN) / `1× BD140` (PNP) Class-AB push-pull sürücü
- **Aktüatör & Sensör:** `N20 12V 120 RPM` redüktörlü DC motor + `3× 100 kΩ` potansiyometre (`POT_FB` 3D brakette motora kuplörlü, `POT_SP` ve `POT_GAIN` breadboard üzerinde)
- **PD Türev Bloğu:** `5× 470 nF 63V` kutupsuz polyester film kondansatör paralel (`C_d = 2.35 µF`) + `R_s = 2.2 kΩ` (sadece geri besleme kolunda — sıfır derivative kick)
- **Koruma:** `2× 1N4004` flyback diyotu, `2× 220 µF 35V` ray filtresi, `3× 100 nF` seramik (2× IC + 1× motor kulakçıkları)

### 3D Baskı Ön İzleme
![3D Montaj Ön Görünüm](3D_Onizlemeler/preview_assembly.png)
