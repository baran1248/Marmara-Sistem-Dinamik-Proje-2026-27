# ME3021 Canlı Malzeme Stok & En Uygun Fiyat Raporu

> **Son Güncelleme:** 27.12.2026 12:55 (TSİ)  
> **Orijinal Referans:** `ME3021 Project Handout.pdf` (`TL081 + L272M + 12V 60RPM + WH148 100K + 2.2 µF Film + 1/4W Metal Film`)  
> **İnteraktif Web Uygulaması:** [GitHub Pages — Malzeme Bulucu](https://baran1248.github.io/Marmara-Sistem-Dinamik-Proje-2026-27/malzeme-bulucu/)

## İki Devre Topolojisi Karşılaştırması (Kargo Dahil)

| Devre Mimarisi | Kapsam | Parça | Kargo | **Genel Toplam** | Alternatif Sayısı | Mağaza |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **🏛️ Orijinal Proje Devresi (TL081 + L272M)** | 11/11 | 646.92 TL | 289.89 TL | **936.81 TL** | 8 | Arkotek Elektronik, Robotistan |
| **🏛️ Orijinal — En Ucuz Tek Mağaza** | 10/11 | 527.26 TL | 149.99 TL | **677.25 TL** | 7 | Robotistan |
| **⚡ Alternatif Push-Pull (TL082 + BD139/BD140)** | 15/15 | 437.35 TL | 269.89 TL | **707.24 TL** | 10 | Motorobit, Robotistan |
| **⚡ Push-Pull — En Ucuz Tek Mağaza** | 15/15 | 572.54 TL | 149.99 TL | **722.53 TL** | 12 | Robotistan |

## 🏛️ Orijinal Proje Devresi Sepeti (`TL081 + L272M`)

| # | BOM Parçası | Handout Orijinali | Seçilen Stoktaki Ürün | Durum | Mağaza | Adet (Min) | Tutar | Stok |
| :---: | :--- | :--- | :--- | :---: | :--- | :---: | :---: | :---: |
| 1 | **Stage 1 Op-Amp (TL081)** | 1× TL081 DIP-8 JFET Op-Amp (Handout Orijinali) | [TL082CN DIP-8 Çift JFET Girişli Operasyonel Yükselteç](https://www.robotistan.com/tl082-dip8-entegre) | ⇄ ALT (T1) | Robotistan | 1× | **12.56 TL** | 90 |
| 2 | **Stage 2 Güç Op-Amp (L272M)** | 1× L272M (L272) DIP-8 Power Op-Amp (Handout Orijinali) | [L2722 DIP-8](https://arkotekelektronik.com/l2722-dip-8) | ⇄ ALT (T1) | Arkotek Elektronik | 1× | **142.89 TL** | 17 |
| 3 | **12V Redüktörlü DC Motor (N20)** | 12V 12mm 60 RPM N20 Redüktörlü DC Motor (Handout Orijinali) | [12V 12mm 120 RPM Redüktörlü Mikro DC Motor](https://www.robotistan.com/12v-12mm-120-rpm-reduktorlu-dc-motor) | ⇄ ALT (T1) | Robotistan | 1× | **197.78 TL** | 79 |
| 4 | **100 kΩ Lineer Potansiyometre** | 100 kΩ WH148 Lineer Potansiyometre, 300° (Handout Orijinali) | [Tek Turlu 100K PT10 10mm Yatay (Düz) Karbon Potansiyometre](https://arkotekelektronik.com/tek-turlu-100k-pt10-10mm-yatay-duz-karbon-potansiyometre) | ⇄ ALT (T1) | Arkotek Elektronik | 3× | **36.15 TL** | 11175 |
| 5 | **10 kΩ Direnç (R1_sp, R1_fb, Rf_base)** | 10 kΩ 1/4W %1 Metal Film Direnç (Handout Orijinali) | [1/4 W 10K Direnç Paketi](https://www.robotistan.com/14w-10k-direnc-paketi-10-adet) | ⇄ ALT (T1) | Robotistan | 50× (min 50) | **12.50 TL** | 36514 |
| 6 | **2.2 kΩ Direnç (Rs — PD Türev Filtresi)** | 2.2 kΩ 1/4W %1 Metal Film Direnç (Handout Orijinali) | [2.7K 1/4W 5% Karbon Film Direnç](https://arkotekelektronik.com/27k-1-4w-karbon-direnc-9566) | ⇄ ALT (T1) | Arkotek Elektronik | 10× (min 10) | **3.10 TL** | 4870 |
| 7 | **PD Türev Kondansatörü (Cd = 2.2 µF Film)** | 1× 2.2 µF Pilkor / Kutupsuz Polyester Film (Handout Orijinali) | [470 nF 400 V Polyester Kondansatör Paketi](https://www.robotistan.com/470nf-400v-polyester-kondansator-paketi-5-adet) | ⇄ ALT (T1) | Robotistan | 5× (min 5) | **35.15 TL** | 92 |
| 8 | **100 nF Seramik Dekuplaj Kondansatörü** | 100 nF (104) 50V+ Seramik Kondansatör (Handout: ≥4 ad.) | [100nF 100V Metalize Polyester Kondansatör](https://arkotekelektronik.com/100nf-100v-polyester-kondansator) | ✅ ORİJİNAL | Arkotek Elektronik | 4× | **18.56 TL** | 75 |
| 9 | **830-Pin Breadboard** | 830 Pin Tam Boy Breadboard (Handout Orijinali) | [Büyük Boy Breadboard  - 830 Pin](https://www.robotistan.com/breadboard-2) | ✅ ORİJİNAL | Robotistan | 1× | **64.54 TL** | 1964 |
| 10 | **Erkek-Erkek (M-M) Jumper Kablo** | 40 Pin 20cm/30cm Erkek-Erkek Jumper (Handout Orijinali) | [30 cm 40 Pin Ayrılabilen Erkek-Erkek M-M Jumper Kablo-300 mm](https://www.robotistan.com/30cm-40-pin-ayrilabilen-erkek-erkek-m-m-jumper-kablo-300-mm) | ✅ ORİJİNAL | Robotistan | 1× | **66.55 TL** | 1006 |
| 11 | **Erkek-Dişi (M-F) Jumper Kablo** | 40 Pin 10cm/20cm Erkek-Dişi Jumper (Handout Orijinali) | [40 Pin Ayrılabilen Dişi-Erkek M-F Jumper Kablo-200 mm](https://www.robotistan.com/40-pin-ayrilabilen-disi-erkek-m-f-jumper-kablo-200-mm) | ⇄ ALT (T1) | Robotistan | 1× | **57.14 TL** | 1928 |

## ⚡ Alternatif Push-Pull Devresi Sepeti (`TL082 + BD139/BD140`)

| # | BOM Parçası | Handout Orijinali | Seçilen Stoktaki Ürün | Durum | Mağaza | Adet (Min) | Tutar | Stok |
| :---: | :--- | :--- | :--- | :---: | :--- | :---: | :---: | :---: |
| 1 | **Çift Op-Amp (TL082CN)** | Handout Orijinali: 1× TL081 + L272M (Push-Pull Alternatifi) | [TL082CN DIP-8 Çift JFET Girişli Operasyonel Yükselteç](https://www.robotistan.com/tl082-dip8-entegre) | ⇄ ALT (T1) | Robotistan | 1× | **12.56 TL** | 90 |
| 2 | **NPN Güç Transistörü (Üst Kol)** | Handout Orijinali: L272M (Push-Pull Alternatifi) | [BD139 - TO126 NPN Transistör](https://www.motorobit.com/bd139-to126-npn-transistor) | ⇄ ALT (T1) | Motorobit | 1× | **3.15 TL** | 5092 |
| 3 | **PNP Güç Transistörü (Alt Kol)** | Handout Orijinali: L272M (Push-Pull Alternatifi) | [BD140 - TO126 PNP Transistör](https://www.motorobit.com/bd140-to126-pnp-transistor) | ⇄ ALT (T1) | Motorobit | 1× | **3.78 TL** | 1992 |
| 4 | **100 Ω Baz Sürücü Direnci** | Push-Pull Ek Parçası (L272M'de gerekmez) | [2 W 68 R Direnç](https://www.robotistan.com/2w-68r) | ⇄ ALT (T1) | Robotistan | 1× | **1.19 TL** | 630 |
| 5 | **Flyback Koruma Diyotu (D1, D2)** | Push-Pull Koruma Ek Parçası (Bizim Sipariş: 1N4004) | [1N4004 - 400V 1A Diyot](https://www.motorobit.com/1n4004-400v-1a-diyot) | ⇄ ALT (T1) | Motorobit | 2× | **1.26 TL** | 2189 |
| 6 | **Ray Filtre Elektrolitik (220 µF)** | Push-Pull Ray Filtresi (Bizim Sipariş: 220 µF 35V) | [220uF 35V Elektrolitik Kondansatör 8x12mm](https://www.motorobit.com/220uf-35v-elektrolitik-kondansator-8x12mm) | ⇄ ALT (T1) | Motorobit | 2× | **3.78 TL** | 1078 |
| 7 | **12V Redüktörlü DC Motor (N20)** | 12V 12mm 60 RPM N20 Redüktörlü DC Motor (Handout Orijinali) | [12V 12mm 120 RPM Redüktörlü Mikro DC Motor](https://www.robotistan.com/12v-12mm-120-rpm-reduktorlu-dc-motor) | ⇄ ALT (T1) | Robotistan | 1× | **197.78 TL** | 79 |
| 8 | **100 kΩ Lineer Potansiyometre** | 100 kΩ WH148 Lineer Potansiyometre, 300° (Handout Orijinali) | [100K Potansiyometre](https://www.motorobit.com/100k-potansiyometre) | ⇄ ALT (T1) | Motorobit | 3× | **24.57 TL** | 10000 |
| 9 | **10 kΩ Direnç (R1_sp, R1_fb, Rf_base)** | 10 kΩ 1/4W %1 Metal Film Direnç (Handout Orijinali) | [10K 1/4W Direnç - 10 Adet](https://www.motorobit.com/10k-14w-direnc-10-adet) | ⇄ ALT (T1) | Motorobit | 1× | **3.15 TL** | 10000 |
| 10 | **2.2 kΩ Direnç (Rs — PD Türev Filtresi)** | 2.2 kΩ 1/4W %1 Metal Film Direnç (Handout Orijinali) | [2.2K 1/4W Direnç - 10 Adet](https://www.motorobit.com/22k-14w-direnc-10-adet) | ⇄ ALT (T1) | Motorobit | 1× | **3.15 TL** | 10000 |
| 11 | **PD Türev Kondansatörü (Cd = 2.2 µF Film)** | 1× 2.2 µF Pilkor / Kutupsuz Polyester Film (Handout Orijinali) | [2.2uF 400VDC 20mm Damla Tipi Polyester Kondansatör](https://www.motorobit.com/22uf-400vdc-20mm-damla-tipi-polyester-kondansator) | ✅ ORİJİNAL | Motorobit | 1× | **11.34 TL** | 587 |
| 12 | **100 nF Seramik Dekuplaj Kondansatörü** | 100 nF (104) 50V+ Seramik Kondansatör (Handout: ≥4 ad.) | [100nF 50V Seramik Kondansatör - 10 Adet](https://www.motorobit.com/100nf-50v-seramik-kondansator-10-adet) | ✅ ORİJİNAL | Motorobit | 1× | **3.15 TL** | 814 |
| 13 | **830-Pin Breadboard** | 830 Pin Tam Boy Breadboard (Handout Orijinali) | [Büyük Boy Breadboard  - 830 Pin](https://www.robotistan.com/breadboard-2) | ✅ ORİJİNAL | Robotistan | 1× | **64.54 TL** | 1964 |
| 14 | **Erkek-Erkek (M-M) Jumper Kablo** | 40 Pin 20cm/30cm Erkek-Erkek Jumper (Handout Orijinali) | [40pin 20cm Erkek-Erkek Jumper Kablo](https://www.motorobit.com/40pin-20cm-erkek-erkek-jumper-kablo) | ✅ ORİJİNAL | Motorobit | 1× | **53.55 TL** | 246 |
| 15 | **Erkek-Dişi (M-F) Jumper Kablo** | 40 Pin 10cm/20cm Erkek-Dişi Jumper (Handout Orijinali) | [40pin 20cm Erkek-Dişi Jumper Kablo](https://www.motorobit.com/40pin-20cm-erkek-disi-jumper-kablo) | ✅ ORİJİNAL | Motorobit | 1× | **50.40 TL** | 492 |

---
*Tekrar çalıştırmak için: `python malzeme-bulucu/scraper/fetch_prices.py`*
