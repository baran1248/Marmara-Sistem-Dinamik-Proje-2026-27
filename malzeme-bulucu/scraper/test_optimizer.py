#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ME3021 Malzeme Bulucu — birim testleri (Handout orijinal vs Push-Pull alternatif)."""

import sys
import pathlib
import unittest

SCRIPT_DIR = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))

from bom_spec import BOM_SLOTS  # noqa: E402
from fetch_prices import (  # noqa: E402
    compute_order_units,
    decode_js_single_quoted,
    detect_pack_size,
    match_product_to_slot,
    optimize_basket,
    parse_min_step,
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

    def test_handout_originals_are_tier0_not_alt(self):
        base = {"store_id": "robotistan", "store_name": "Robotistan", "product_id": "1",
                "price_tl": 20.0, "stock": 10, "in_stock": True, "url": ""}
        m_tl081 = match_product_to_slot({**base, "name": "TL081CP JFET DIP8 Op-Amp"}, SLOT_MAP["opamp_s1"])
        self.assertIsNotNone(m_tl081)
        self.assertEqual(m_tl081["tier"], 0)
        self.assertFalse(m_tl081["is_alternative"])

        m_l272m = match_product_to_slot({**base, "name": "L272M (L272) DIP-8"}, SLOT_MAP["power_opamp"])
        self.assertIsNotNone(m_l272m)
        self.assertEqual(m_l272m["tier"], 0)
        self.assertFalse(m_l272m["is_alternative"])

        m_60rpm = match_product_to_slot({**base, "name": "12V 12mm 60 RPM Redüktörlü DC Motor"}, SLOT_MAP["dc_motor"])
        self.assertIsNotNone(m_60rpm)
        self.assertFalse(m_60rpm["is_alternative"])

        m_2u2 = match_product_to_slot({**base, "name": "2.2uF 63V Polyester Film Kondansatör"}, SLOT_MAP["cd_cap"])
        self.assertIsNotNone(m_2u2)
        self.assertEqual(m_2u2["tier"], 0)
        self.assertFalse(m_2u2["is_alternative"])

    def test_ordered_pushpull_parts_are_marked_alternative(self):
        base = {"store_id": "robotistan", "store_name": "Robotistan", "product_id": "2",
                "price_tl": 20.0, "stock": 10, "in_stock": True, "url": ""}
        m_tl082 = match_product_to_slot({**base, "name": "TL082CN DIP-8 Çift JFET Op-Amp"}, SLOT_MAP["pp_opamp"])
        self.assertIsNotNone(m_tl082)
        self.assertTrue(m_tl082["is_alternative"])

        m_bd139 = match_product_to_slot({**base, "name": "BD139 TO-126 NPN Transistör"}, SLOT_MAP["pp_npn"])
        self.assertIsNotNone(m_bd139)
        self.assertTrue(m_bd139["is_alternative"])

        m_120rpm = match_product_to_slot({**base, "name": "12V 12mm 120 RPM Redüktörlü DC Motor"}, SLOT_MAP["dc_motor"])
        self.assertIsNotNone(m_120rpm)
        self.assertTrue(m_120rpm["is_alternative"])

        m_470nf = match_product_to_slot({**base, "name": "470 nF 63V Polyester Kondansatör"}, SLOT_MAP["cd_cap"])
        self.assertIsNotNone(m_470nf)
        self.assertTrue(m_470nf["is_alternative"])
        self.assertEqual(m_470nf["qty_min"], 5)

    def test_smd_and_electrolytic_rejected(self):
        prod = {"store_id": "direnc", "store_name": "Direnc.net", "product_id": "1",
                "name": "TL081CD SOIC-8 SMD OpAmp", "price_tl": 5.0, "stock": 100, "in_stock": True, "url": ""}
        self.assertIsNone(match_product_to_slot(prod, SLOT_MAP["opamp_s1"]))

        bad_cap = {**prod, "name": "2.2uF 50V Elektrolitik Kondansatör"}
        self.assertIsNone(match_product_to_slot(bad_cap, SLOT_MAP["cd_cap"]))

    def test_pack_size_ignores_breadboard_pins(self):
        self.assertEqual(detect_pack_size("830 Pin Breadboard", False), 1)
        self.assertEqual(detect_pack_size("40 Pin 20cm Erkek-Erkek Jumper", False), 1)
        self.assertEqual(detect_pack_size("10K Direnç 50'li Paket", True), 50)
        self.assertEqual(detect_pack_size("1N4007 Diyot 10 Adet", True), 10)

    def test_parse_min_step_and_rounding(self):
        # Robotistan: ProductCount1020279 min=50 step=50 (related rbt9-quantity min=1 step=1 ignored)
        html_rbt = (
            '<input type="number" class="form-control" id="ProductCount1020279" min="50" step="50" value="50">'
            '<input id="rbt9-quantity" type="number" min="1" step="1" value="1">'
        )
        self.assertEqual(parse_min_step(html_rbt, "10202"), (50, 50))

        # Direnc.net: product-count-702166 min=50 step=1
        html_dir = (
            '<input type="number" id="product-count-999999" min="1" step="1" value="1">'
            '<input type="number" data-qa="qty-input" id="product-count-702166" min="50" step="1" value="50">'
        )
        self.assertEqual(parse_min_step(html_dir, "702"), (50, 1))

        # Arkotek: ProductCount74552171 min=10 step=10
        html_ark = '<input type="number" id="ProductCount74552171" min="10" step="10" value="10">'
        self.assertEqual(parse_min_step(html_ark, "74552"), (10, 10))

        # compute_order_units rounding
        self.assertEqual(compute_order_units(3, 1, 50, 50), 50)
        self.assertEqual(compute_order_units(51, 1, 50, 50), 100)
        self.assertEqual(compute_order_units(51, 1, 50, 1), 51)
        self.assertEqual(compute_order_units(3, 10, 1, 1), 1)
        self.assertEqual(compute_order_units(5, 1, 5, 5), 5)

    def test_global_optimizer_shipping_tradeoff(self):
        stores = [
            {"id": "s1", "name": "Store1", "shipping_tl": 100.0, "free_shipping_tl": 2000.0},
            {"id": "s2", "name": "Store2", "shipping_tl": 100.0, "free_shipping_tl": 2000.0},
        ]
        slots = [{"id": "a"}, {"id": "b"}]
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


if __name__ == "__main__":
    unittest.main(verbosity=2)
