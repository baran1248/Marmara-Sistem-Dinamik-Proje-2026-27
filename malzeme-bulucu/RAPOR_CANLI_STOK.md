# ME3021 Canlı Malzeme Stok & En Uygun Fiyat Raporu

> **Son Güncelleme:** 25.12.2026 12:29 (TSİ)  
> **Orijinal Referans:** `ME3021 Project Handout.pdf` (`TL081 + L272M + 12V 60RPM + WH148 100K + 2.2 µF Film + 1/4W Metal Film`)  
> **İnteraktif Web Uygulaması:** [GitHub Pages — Malzeme Bulucu](https://baran1248.github.io/Marmara-Sistem-Dinamik-Proje-2026-27/malzeme-bulucu/)

## İki Devre Topolojisi Karşılaştırması (Kargo Dahil)

| Devre Mimarisi | Kapsam | Parça | Kargo | **Genel Toplam** | Alternatif Sayısı | Mağaza |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **🏛️ Orijinal Proje Devresi (TL081 + L272M)** | 11/11 | 619.94 TL | 289.89 TL | **909.83 TL** | 8 | Arkotek Elektronik, Robotistan |
| **🏛️ Orijinal — En Ucuz Tek Mağaza** | 10/11 | 479.80 TL | 149.99 TL | **629.79 TL** | 7 | Robotistan |
| **⚡ Alternatif Push-Pull (TL082 + BD139/BD140)** | 15/15 | 519.82 TL | 149.99 TL | **669.81 TL** | 12 | Robotistan |
| **⚡ Push-Pull — En Ucuz Tek Mağaza** | 15/15 | 519.82 TL | 149.99 TL | **669.81 TL** | 12 | Robotistan |

## 🏛️ Orijinal Proje Devresi Sepeti (`TL081 + L272M`)

| # | BOM Parçası | Handout Orijinali | Seçilen Stoktaki Ürün | Durum | Mağaza | Tutar | Stok |
| :---: | :--- | :--- | :--- | :---: | :--- | :---: | :---: |
| 1 | **Stage 1 Op-Amp (TL081)** | 1× TL081 DIP-8 JFET Op-Amp (Handout Orijinali) | [TL082CN DIP-8 Çift JFET Girişli Operasyonel Yükselteç](https://www.robotistan.com/tl082-dip8-entegre) | ⇄ ALT (T1) | Robotistan | **12.55 TL** | 99 |
| 2 | **Stage 2 Güç Op-Amp (L272M)** | 1× L272M (L272) DIP-8 Power Op-Amp (Handout Orijinali) | [L2722 DIP-8](https://arkotekelektronik.com/l2722-dip-8) | ⇄ ALT (T1) | Arkotek Elektronik | **142.78 TL** | 17 |
| 3 | **12V Redüktörlü DC Motor (N20)** | 12V 12mm 60 RPM N20 Redüktörlü DC Motor (Handout Orijinali) | [12V 12mm 120 RPM Redüktörlü Mikro DC Motor](https://www.robotistan.com/12v-12mm-120-rpm-reduktorlu-dc-motor) | ⇄ ALT (T1) | Robotistan | **197.62 TL** | 82 |
| 4 | **100 kΩ Lineer Potansiyometre** | 100 kΩ WH148 Lineer Potansiyometre, 300° (Handout Orijinali) | [Tek Turlu 100K PT10 10mm Yatay (Düz) Karbon Potansiyometre](https://arkotekelektronik.com/tek-turlu-100k-pt10-10mm-yatay-duz-karbon-potansiyometre) | ⇄ ALT (T1) | Arkotek Elektronik | **36.12 TL** | 11175 |
| 5 | **10 kΩ Direnç (R1_sp, R1_fb, Rf_base)** | 10 kΩ 1/4W %1 Metal Film Direnç (Handout Orijinali) | [1/4 W 10K Direnç Paketi](https://www.robotistan.com/14w-10k-direnc-paketi-10-adet) | ⇄ ALT (T1) | Robotistan | **0.75 TL** | 38314 |
| 6 | **2.2 kΩ Direnç (Rs — PD Türev Filtresi)** | 2.2 kΩ 1/4W %1 Metal Film Direnç (Handout Orijinali) | [1/4 W 2.2K Direnç Paketi](https://www.robotistan.com/14w-2k2-direnc-paketi-10-adet) | ⇄ ALT (T1) | Robotistan | **0.25 TL** | 22491 |
| 7 | **PD Türev Kondansatörü (Cd = 2.2 µF Film)** | 1× 2.2 µF Pilkor / Kutupsuz Polyester Film (Handout Orijinali) | [470 nF 63V Polyester Kondansatör Paketi](https://www.robotistan.com/470nf-polyester-kondansator-paketi-5-adet) | ⇄ ALT (T1) | Robotistan | **35.15 TL** | 5 |
| 8 | **100 nF Seramik Dekuplaj Kondansatörü** | 100 nF (104) 50V+ Seramik Kondansatör (Handout: ≥4 ad.) | [100 nF Seramik Kondansatör Paketi](https://www.robotistan.com/100nf-seramik-kondansator-paketi-10-adet) | ✅ ORİJİNAL | Robotistan | **4.76 TL** | 16559 |
| 9 | **830-Pin Breadboard** | 830 Pin Tam Boy Breadboard (Handout Orijinali) | [Büyük Boy Breadboard  - 830 Pin](https://www.robotistan.com/breadboard-2) | ✅ ORİJİNAL | Robotistan | **64.49 TL** | 2034 |
| 10 | **Erkek-Erkek (M-M) Jumper Kablo** | 40 Pin 20cm/30cm Erkek-Erkek Jumper (Handout Orijinali) | [30 cm 40 Pin Ayrılabilen Erkek-Erkek M-M Jumper Kablo-300 mm](https://www.robotistan.com/30cm-40-pin-ayrilabilen-erkek-erkek-m-m-jumper-kablo-300-mm) | ✅ ORİJİNAL | Robotistan | **66.50 TL** | 1076 |
| 11 | **Erkek-Dişi (M-F) Jumper Kablo** | 40 Pin 10cm/20cm Erkek-Dişi Jumper (Handout Orijinali) | [40 Pin Ayrılabilen Dişi-Erkek F-M Jumper Kablo - 100mm](https://www.robotistan.com/40-pin-ayrilabilen-disi-erkek-f-m-jumper-kablo-100mm) | ⇄ ALT (T1) | Robotistan | **58.97 TL** | 1326 |

## ⚡ Alternatif Push-Pull Devresi Sepeti (`TL082 + BD139/BD140`)

| # | BOM Parçası | Handout Orijinali | Seçilen Stoktaki Ürün | Durum | Mağaza | Tutar | Stok |
| :---: | :--- | :--- | :--- | :---: | :--- | :---: | :---: |
| 1 | **Çift Op-Amp (TL082CN)** | Handout Orijinali: 1× TL081 + L272M (Push-Pull Alternatifi) | [TL082CN DIP-8 Çift JFET Girişli Operasyonel Yükselteç](https://www.robotistan.com/tl082-dip8-entegre) | ⇄ ALT (T1) | Robotistan | **12.55 TL** | 99 |
| 2 | **NPN Güç Transistörü (Üst Kol)** | Handout Orijinali: L272M (Push-Pull Alternatifi) | [BD139- 1.5A 80V TO126 NPN Transistörü](https://www.robotistan.com/bd139-15a-90v-npn-to126) | ⇄ ALT (T1) | Robotistan | **18.82 TL** | 56 |
| 3 | **PNP Güç Transistörü (Alt Kol)** | Handout Orijinali: L272M (Push-Pull Alternatifi) | [BD138 PNP 1.5A 60V Tip Güç Transistörü - TO126](https://www.robotistan.com/bd138-15a-60v-pnp-to126) | ⇄ ALT (T1) | Robotistan | **10.67 TL** | 30 |
| 4 | **100 Ω Baz Sürücü Direnci** | Push-Pull Ek Parçası (L272M'de gerekmez) | [1/4 W 100 R Direnç Paketi](https://www.robotistan.com/14w-100r-direnc-paketi-10-adet) | ⇄ ALT (T1) | Robotistan | **0.25 TL** | 3965 |
| 5 | **Flyback Koruma Diyotu (D1, D2)** | Push-Pull Koruma Ek Parçası (Bizim Sipariş: 1N4004) | [1N4007 - 1000 V 1 A Aksiyel Tipli Diyot Paketi](https://www.robotistan.com/1n4007-1000v-1a-aksiyel-tipli-diyot-paketi-10-adet) | ⇄ ALT (T1) | Robotistan | **1.88 TL** | 14852 |
| 6 | **Ray Filtre Elektrolitik (220 µF)** | Push-Pull Ray Filtresi (Bizim Sipariş: 220 µF 35V) | [220 uF 25 V Elektrolit Kondansatör](https://www.robotistan.com/220uf-25v-elektrolit-kondansator) | ⇄ ALT (T1) | Robotistan | **8.40 TL** | 397 |
| 7 | **12V Redüktörlü DC Motor (N20)** | 12V 12mm 60 RPM N20 Redüktörlü DC Motor (Handout Orijinali) | [12V 12mm 120 RPM Redüktörlü Mikro DC Motor](https://www.robotistan.com/12v-12mm-120-rpm-reduktorlu-dc-motor) | ⇄ ALT (T1) | Robotistan | **197.62 TL** | 82 |
| 8 | **100 kΩ Lineer Potansiyometre** | 100 kΩ WH148 Lineer Potansiyometre, 300° (Handout Orijinali) | [50K Potansiyometre - WH148](https://www.robotistan.com/50k-potansiyometre-ayarli-direnc) | ⇄ ALT (T2) | Robotistan | **38.76 TL** | 258 |
| 9 | **10 kΩ Direnç (R1_sp, R1_fb, Rf_base)** | 10 kΩ 1/4W %1 Metal Film Direnç (Handout Orijinali) | [1/4 W 10K Direnç Paketi](https://www.robotistan.com/14w-10k-direnc-paketi-10-adet) | ⇄ ALT (T1) | Robotistan | **0.75 TL** | 38314 |
| 10 | **2.2 kΩ Direnç (Rs — PD Türev Filtresi)** | 2.2 kΩ 1/4W %1 Metal Film Direnç (Handout Orijinali) | [1/4 W 2.2K Direnç Paketi](https://www.robotistan.com/14w-2k2-direnc-paketi-10-adet) | ⇄ ALT (T1) | Robotistan | **0.25 TL** | 22491 |
| 11 | **PD Türev Kondansatörü (Cd = 2.2 µF Film)** | 1× 2.2 µF Pilkor / Kutupsuz Polyester Film (Handout Orijinali) | [470 nF 63V Polyester Kondansatör Paketi](https://www.robotistan.com/470nf-polyester-kondansator-paketi-5-adet) | ⇄ ALT (T1) | Robotistan | **35.15 TL** | 5 |
| 12 | **100 nF Seramik Dekuplaj Kondansatörü** | 100 nF (104) 50V+ Seramik Kondansatör (Handout: ≥4 ad.) | [100 nF Seramik Kondansatör Paketi](https://www.robotistan.com/100nf-seramik-kondansator-paketi-10-adet) | ✅ ORİJİNAL | Robotistan | **4.76 TL** | 16559 |
| 13 | **830-Pin Breadboard** | 830 Pin Tam Boy Breadboard (Handout Orijinali) | [Büyük Boy Breadboard  - 830 Pin](https://www.robotistan.com/breadboard-2) | ✅ ORİJİNAL | Robotistan | **64.49 TL** | 2034 |
| 14 | **Erkek-Erkek (M-M) Jumper Kablo** | 40 Pin 20cm/30cm Erkek-Erkek Jumper (Handout Orijinali) | [30 cm 40 Pin Ayrılabilen Erkek-Erkek M-M Jumper Kablo-300 mm](https://www.robotistan.com/30cm-40-pin-ayrilabilen-erkek-erkek-m-m-jumper-kablo-300-mm) | ✅ ORİJİNAL | Robotistan | **66.50 TL** | 1076 |
| 15 | **Erkek-Dişi (M-F) Jumper Kablo** | 40 Pin 10cm/20cm Erkek-Dişi Jumper (Handout Orijinali) | [40 Pin Ayrılabilen Dişi-Erkek F-M Jumper Kablo - 100mm](https://www.robotistan.com/40-pin-ayrilabilen-disi-erkek-f-m-jumper-kablo-100mm) | ⇄ ALT (T1) | Robotistan | **58.97 TL** | 1326 |

---
*Tekrar çalıştırmak için: `python malzeme-bulucu/scraper/fetch_prices.py`*
