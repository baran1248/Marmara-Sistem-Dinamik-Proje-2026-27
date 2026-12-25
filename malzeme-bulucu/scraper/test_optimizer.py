#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ME3021 Malzeme Bulucu — birim testleri (güvenlik filtreleri, UTF-8, paket hesabı, optimizer)."""

import sys
import pathlib
import unittest

SCRIPT_DIR = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))

from bom_spec import BOM_SLOTS  # noqa: E402
from fetch_prices import (  # noqa: E402
    decode_js_single_quoted,
    detect_pack_size,
    match_product_to_slot,
    optimize_basket,
)

SLOT_MAP = {s["id"]: s for s in BOM_SLOTS}


class TestMaterialFinder(unittest.TestCase):
    def test_turkish_utf8_unescape(self):
        raw = r'{"name":"Diren\u00e7 şŞ ğĞ çÇ öÖ üÜ ıİ 10K \u03a9","url":"\/test"}'
        decoded = decode_js_single_quoted(raw)
        self.assertIn("Direnç", decoded)
        self.assertIn("şŞ ğĞ çÇ öÖ üÜ ıİ", decoded)
        self.assertIn("Ω", decoded)
        self.assertIn("/test", decoded)

    def test_smd_rejected_for_dip8_opamp(self):
        prod = {"store_id": "direnc", "store_name": "Direnc.net", "product_id": "1",
                "name": "TL082CDT SOIC-8 SMD OpAmp Entegresi", "price_tl": 5.0, "stock": 100, "in_stock": True, "url": ""}
        self.assertIsNone(match_product_to_slot(prod, SLOT_MAP["opamp"]))

        good = {**prod, "product_id": "2", "name": "TL082CN DIP-8 Çift JFET Op-Amp", "price_tl": 12.0}
        m = match_product_to_slot(good, SLOT_MAP["opamp"])
        self.assertIsNotNone(m)
        self.assertEqual(m["tier"], 0)

    def test_electrolytic_rejected_for_cd_cap(self):
        bad = {"store_id": "robotistan", "store_name": "Robotistan", "product_id": "1",
               "name": "2.2uF 50V Elektrolitik Kondansatör", "price_tl": 3.0, "stock": 50, "in_stock": True, "url": ""}
        self.assertIsNone(match_product_to_slot(bad, SLOT_MAP["cd_cap"]))

        good_film = {**bad, "product_id": "2", "name": "2.2uF 63V Polyester Film Kondansatör", "price_tl": 9.0}
        m = match_product_to_slot(good_film, SLOT_MAP["cd_cap"])
        self.assertIsNotNone(m)
        self.assertEqual(m["tier"], 1)
        self.assertEqual(m["qty_min"], 1)

    def test_resistor_value_boundaries(self):
        r100k = {"store_id": "direnc", "store_name": "Direnc.net", "product_id": "1",
                 "name": "100K 1/4W Direnç 10 Adet", "price_tl": 5.0, "stock": 50, "in_stock": True, "url": ""}
        self.assertIsNone(match_product_to_slot(r100k, SLOT_MAP["r_10k"]))
        self.assertIsNone(match_product_to_slot(r100k, SLOT_MAP["r_100"]))

        r10k_pack = {**r100k, "product_id": "2", "name": "10K 1/4W Karbon Film Direnç (50 Adet)", "price_tl": 15.0}
        m = match_product_to_slot(r10k_pack, SLOT_MAP["r_10k"])
        self.assertIsNotNone(m)
        self.assertEqual(m["pack_size"], 50)
        self.assertEqual(m["packs_min"], 1)
        self.assertEqual(m["packs_rec"], 1)

    def test_motor_rejects_6v(self):
        bad = {"store_id": "robotistan", "store_name": "Robotistan", "product_id": "1",
               "name": "6V 12mm 120 RPM N20 Redüktörlü DC Motor", "price_tl": 120.0, "stock": 10, "in_stock": True, "url": ""}
        self.assertIsNone(match_product_to_slot(bad, SLOT_MAP["dc_motor"]))

        good = {**bad, "product_id": "2", "name": "12V 12mm 120 RPM Redüktörlü DC Motor", "price_tl": 180.0}
        m = match_product_to_slot(good, SLOT_MAP["dc_motor"])
        self.assertIsNotNone(m)
        self.assertEqual(m["tier"], 0)

    def test_pack_size_ignores_breadboard_pins(self):
        self.assertEqual(detect_pack_size("830 Pin Breadboard", False), 1)
        self.assertEqual(detect_pack_size("40 Pin 20cm Erkek-Erkek Jumper", False), 1)
        self.assertEqual(detect_pack_size("10K Direnç 50'li Paket", True), 50)
        self.assertEqual(detect_pack_size("1N4007 Diyot 10 Adet", True), 10)

    def test_global_optimizer_shipping_tradeoff(self):
        stores = [
            {"id": "s1", "name": "Store1", "shipping_tl": 100.0, "free_shipping_tl": 2000.0},
            {"id": "s2", "name": "Store2", "shipping_tl": 100.0, "free_shipping_tl": 2000.0},
        ]
        slots = [{"id": "a"}, {"id": "b"}]
        # Parça tasarrufu sadece 10 TL, ekstra kargo 100 TL -> Tek mağaza kazanmalı!
        offers = {
            "a": [
                {"store_id": "s1", "product_id": "a1", "in_stock": True, "tier": 0, "is_alternative": False, "price_tl": 50.0, "line_total_min_tl": 50.0, "line_total_rec_tl": 50.0},
                {"store_id": "s2", "product_id": "a2", "in_stock": True, "tier": 0, "is_alternative": False, "price_tl": 40.0, "line_total_min_tl": 40.0, "line_total_rec_tl": 40.0},
            ],
            "b": [
                {"store_id": "s1", "product_id": "b1", "in_stock": True, "tier": 0, "is_alternative": False, "price_tl": 50.0, "line_total_min_tl": 50.0, "line_total_rec_tl": 50.0},
            ],
        }
        res = optimize_basket(slots, offers, stores, mode="global", qty_mode="min", max_tier=2)
        self.assertEqual(res["store_ids"], ["s1"])
        self.assertEqual(res["grand_total_tl"], 200.0)

        # Şimdi parça tasarrufu 150 TL (> 100 TL kargo) -> İki mağaza kazanmalı!
        offers["a"][1]["line_total_min_tl"] = 40.0
        offers["a"][0]["line_total_min_tl"] = 190.0
        res2 = optimize_basket(slots, offers, stores, mode="global", qty_mode="min", max_tier=2)
        self.assertEqual(res2["store_ids"], ["s1", "s2"])
        self.assertEqual(res2["grand_total_tl"], 290.0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
