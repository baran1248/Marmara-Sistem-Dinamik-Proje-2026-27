#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ME3021 Canlı Malzeme Bulucu & Alternatif Parça Optimizatörü.

- 5 Türk elektronik mağazasından canlı T-Soft PRODUCT_DATA verilerini çeker.
- Tier 0 (ORİJİNAL) = ME3021 Project Handout.pdf içindeki gerçek parçalar.
- Hem Orijinal Proje Devresi (TL081 + L272M) hem de Alternatif Push-Pull
  (TL082 + BD139/BD140) topolojilerini ayrı ayrı optimize eder.
- Sıfır harici bağımlılık (yalnızca Python 3.11+ standart kütüphanesi).
"""

from __future__ import annotations

import concurrent.futures
import datetime as dt
import itertools
import json
import math
import pathlib
import re
import ssl
import sys
import urllib.parse
import urllib.request
from typing import Any, Dict, List, Optional, Tuple

SCRIPT_DIR = pathlib.Path(__file__).resolve().parent
APP_DIR = SCRIPT_DIR.parent
DATA_DIR = APP_DIR / "data"

sys.path.insert(0, str(SCRIPT_DIR))
from bom_spec import BOM_SLOTS, STORES, STORE_MAP  # noqa: E402

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/131.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "tr-TR,tr;q=0.9,en;q=0.7",
}

_PRODUCT_DATA_RE = re.compile(r"PRODUCT_DATA\.push\(JSON\.parse\('((?:\\.|[^'\\])*)'\)\)")
_PACK_RE = re.compile(
    r"(?:^|[\s(\[/\-])(\d{1,3})\s*(?:['’]?\s*(?:adet|ad\.?|pcs|paket|lı|li|lu|lü))\b",
    re.IGNORECASE,
)


def decode_js_single_quoted(raw: str) -> str:
    """JS tek tırnaklı string literal'ini UTF-8 Türkçe karakterleri bozmadan çözer."""
    out: List[str] = []
    i = 0
    n = len(raw)
    while i < n:
        ch = raw[i]
        if ch == "\\" and i + 1 < n:
            nxt = raw[i + 1]
            if nxt == "u" and i + 5 < n:
                hex_part = raw[i + 2 : i + 6]
                try:
                    out.append(chr(int(hex_part, 16)))
                    i += 6
                    continue
                except ValueError:
                    pass
            if nxt == "'":
                out.append("'")
            elif nxt == '"':
                out.append('"')
            elif nxt == "\\":
                out.append("\\")
            elif nxt == "/":
                out.append("/")
            elif nxt == "n":
                out.append("\n")
            elif nxt == "r":
                out.append("\r")
            elif nxt == "t":
                out.append("\t")
            else:
                out.append(nxt)
            i += 2
        else:
            out.append(ch)
            i += 1
    return "".join(out)


def parse_product_data(html: str, store: Dict[str, Any]) -> List[Dict[str, Any]]:
    products: List[Dict[str, Any]] = []
    seen_ids = set()

    for m in _PRODUCT_DATA_RE.finditer(html):
        raw_js = m.group(1)
        try:
            json_str = decode_js_single_quoted(raw_js)
            obj = json.loads(json_str)
        except (ValueError, json.JSONDecodeError):
            continue

        pid = str(obj.get("id") or "").strip()
        name = str(obj.get("name") or "").strip()
        if not pid or not name or pid in seen_ids:
            continue

        curr_code = str(obj.get("currency_code") or obj.get("currency_target") or "").upper()
        if curr_code and curr_code not in ("TL", "TRY"):
            continue

        raw_price = obj.get("total_sale_price")
        if raw_price is None:
            raw_price = obj.get("total_price")
        if raw_price is None:
            raw_price = obj.get("sale_price")
        try:
            price_tl = round(float(raw_price), 2)
        except (TypeError, ValueError):
            continue
        if price_tl <= 0:
            continue

        try:
            stock = int(float(obj.get("quantity") or 0))
        except (TypeError, ValueError):
            stock = 0

        rel_url = str(obj.get("url") or "").strip()
        full_url = urllib.parse.urljoin(store["base_url"] + "/", rel_url.lstrip("/")) if rel_url else store["base_url"]

        seen_ids.add(pid)
        products.append(
            {
                "store_id": store["id"],
                "store_name": store["name"],
                "product_id": pid,
                "name": name,
                "brand": str(obj.get("brand") or "").strip(),
                "category": str(obj.get("category") or "").strip(),
                "price_tl": price_tl,
                "stock": stock,
                "in_stock": stock > 0,
                "url": full_url,
                "code": str(obj.get("code") or "").strip(),
            }
        )

    return products


def detect_pack_size(name: str, countable_pack: bool) -> int:
    if not countable_pack:
        return 1
    for m in _PACK_RE.finditer(name):
        qty = int(m.group(1))
        if 2 <= qty <= 500:
            tail = name[m.end() : m.end() + 10].lower()
            if re.match(r"^\s*(?:v|w|a|ma|ohm|r|k|nf|uf|µf|pf|cm|mm|rpm|pin)\b", tail):
                continue
            return qty
    return 1


def match_product_to_slot(product: Dict[str, Any], slot: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    name = product["name"]
    name_norm = name.replace("µ", "u").replace("Ω", " ohm")

    for pat in slot.get("global_reject", []):
        if re.search(pat, name_norm, re.IGNORECASE):
            return None

    pack_size = detect_pack_size(name, bool(slot.get("countable_pack", False)))
    unit_price_tl = product["price_tl"] / max(1, pack_size)
    max_unit = float(slot.get("max_unit_price_tl", 99999.0))
    if unit_price_tl > max_unit:
        return None

    for variant in slot["variants"]:
        must_ok = all(re.search(pat, name_norm, re.IGNORECASE) for pat in variant.get("must_match", []))
        if not must_ok:
            continue
        if any(re.search(pat, name_norm, re.IGNORECASE) for pat in variant.get("reject", [])):
            continue

        qty_min = int(variant.get("qty_min", slot["qty_min"]))
        qty_rec = int(variant.get("qty_rec", slot["qty_rec"]))
        packs_min = math.ceil(qty_min / pack_size)
        packs_rec = math.ceil(qty_rec / pack_size)
        line_total_min = round(packs_min * product["price_tl"], 2)
        line_total_rec = round(packs_rec * product["price_tl"], 2)
        tier = int(variant["tier"])
        is_alt = bool(variant.get("force_alternative", False)) or tier > 0

        return {
            **product,
            "slot_id": slot["id"],
            "variant_id": variant["id"],
            "variant_label": variant["label_tr"],
            "tier": tier,
            "is_alternative": is_alt,
            "pack_size": pack_size,
            "min_order": 1,
            "order_step": 1,
            "effective_unit_price_tl": round(unit_price_tl, 4),
            "qty_min": qty_min,
            "qty_rec": qty_rec,
            "packs_min": packs_min,
            "packs_rec": packs_rec,
            "line_total_min_tl": line_total_min,
            "line_total_rec_tl": line_total_rec,
            "replacement_note_tr": variant.get("replacement_note_tr", ""),
            "pinout_warning_tr": variant.get("pinout_warning_tr", ""),
            "electrical_params": variant.get("electrical_params", {}),
        }

    return None


def parse_min_step(html: str, product_id: str) -> Tuple[int, int]:
    """
    Ürün detay sayfasındaki miktar <input> etiketinden (min, step) değerlerini okur.
    Öncelik sırası:
      1. Tam ürün ID eşleşmesi: ProductCount{id}... veya product-count-{id}...
      2. data-qa="qty-input"
      3. İlk ProductCount / product-count- alanı
    """
    pid_esc = re.escape(str(product_id))
    patterns = [
        rf'<input[^>]*id=["\'](?:ProductCount|product-count-){pid_esc}\d*["\'][^>]*>',
        r'<input[^>]*data-qa=["\']qty-input["\'][^>]*>',
        r'<input[^>]*id=["\'](?:ProductCount|product-count-)\d+["\'][^>]*>',
    ]
    tag = ""
    for pat in patterns:
        m = re.search(pat, html, re.IGNORECASE)
        if m:
            tag = m.group(0)
            break

    min_order = 1
    order_step = 1
    if tag:
        m_min = re.search(r'\bmin=["\'](\d+)["\']', tag, re.IGNORECASE)
        if m_min:
            min_order = max(1, int(m_min.group(1)))
        m_step = re.search(r'\bstep=["\'](\d+)["\']', tag, re.IGNORECASE)
        if m_step:
            order_step = max(1, int(m_step.group(1)))
        else:
            m_inc = re.search(r'data-increment=["\'](\d+)["\']', html, re.IGNORECASE)
            if m_inc:
                order_step = max(1, int(m_inc.group(1)))
    return min_order, order_step


def compute_order_units(needed_qty: int, pack_size: int, min_order: int = 1, order_step: int = 1) -> int:
    """İhtiyaç duyulan adedi paket boyutu, minimum sipariş ve artış adımına (step) göre yuvarlar."""
    raw = math.ceil(needed_qty / max(1, pack_size))
    mo = max(1, int(min_order))
    st = max(1, int(order_step))
    if raw <= mo:
        return mo
    return mo + math.ceil((raw - mo) / st) * st


def fetch_detail_min_step(url: str, product_id: str, ctx: ssl.SSLContext, timeout: int = 12) -> Tuple[int, int]:
    """Ürün detay sayfasını indirip (min_order, order_step) döndürür."""
    for attempt in range(2):
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=timeout, context=ctx) as resp:
                html = resp.read().decode("utf-8", errors="ignore")
                return parse_min_step(html, product_id)
        except Exception:
            if attempt == 1:
                return (1, 1)
    return (1, 1)


def fetch_search_page(store: Dict[str, Any], query: str, ctx: ssl.SSLContext, timeout: int = 14) -> List[Dict[str, Any]]:
    url = store["search_url"].format(query=urllib.parse.quote_plus(query))
    for attempt in range(2):
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=timeout, context=ctx) as resp:
                html = resp.read().decode("utf-8", errors="ignore")
                return parse_product_data(html, store)
        except Exception:
            if attempt == 1:
                return []
    return []


def slots_for_topology(slots: List[Dict[str, Any]], topology: str) -> List[Dict[str, Any]]:
    return [s for s in slots if s.get("topology", "shared") in ("shared", topology)]


def optimize_basket(
    slots: List[Dict[str, Any]],
    offers_by_slot: Dict[str, List[Dict[str, Any]]],
    stores: List[Dict[str, Any]],
    mode: str = "global",
    qty_mode: str = "min",
    max_tier: int = 2,
    allowed_store_ids: Optional[List[str]] = None,
) -> Dict[str, Any]:
    active_stores = [s for s in stores if (allowed_store_ids is None or s["id"] in allowed_store_ids)]
    store_lookup = {s["id"]: s for s in active_stores}
    price_key = "line_total_min_tl" if qty_mode == "min" else "line_total_rec_tl"

    def eval_subset(subset_ids: Tuple[str, ...]) -> Dict[str, Any]:
        subset_set = set(subset_ids)
        chosen: Dict[str, Optional[Dict[str, Any]]] = {}
        store_subtotals: Dict[str, float] = {}
        parts_total = 0.0
        found = 0

        for slot in slots:
            sid = slot["id"]
            cands = [
                o
                for o in offers_by_slot.get(sid, [])
                if o["in_stock"] and o["store_id"] in subset_set and o["tier"] <= max_tier
            ]
            if not cands:
                chosen[sid] = None
                continue
            best = min(cands, key=lambda o: (o[price_key], o["tier"], o["price_tl"]))
            chosen[sid] = best
            found += 1
            cost = best[price_key]
            parts_total += cost
            st = best["store_id"]
            store_subtotals[st] = store_subtotals.get(st, 0.0) + cost

        shipping_breakdown: Dict[str, float] = {}
        shipping_total = 0.0
        for st, sub in store_subtotals.items():
            cfg = store_lookup[st]
            ship = 0.0 if sub >= cfg["free_shipping_tl"] else cfg["shipping_tl"]
            shipping_breakdown[st] = round(ship, 2)
            shipping_total += ship

        parts_total = round(parts_total, 2)
        shipping_total = round(shipping_total, 2)
        grand_total = round(parts_total + shipping_total, 2)
        return {
            "store_ids": sorted(store_subtotals.keys()),
            "found_count": found,
            "total_slots": len(slots),
            "parts_total_tl": parts_total,
            "shipping_total_tl": shipping_total,
            "grand_total_tl": grand_total,
            "store_subtotals": {k: round(v, 2) for k, v in store_subtotals.items()},
            "shipping_breakdown": shipping_breakdown,
            "chosen": {k: (v["store_id"] + ":" + v["product_id"] if v else None) for k, v in chosen.items()},
            "alt_count": sum(1 for v in chosen.values() if v and v["is_alternative"]),
        }

    if mode == "single":
        results = [eval_subset((s["id"],)) for s in active_stores]
        results.sort(key=lambda r: (-r["found_count"], r["grand_total_tl"]))
        return results[0] if results else eval_subset(())

    if mode == "parts_only":
        return eval_subset(tuple(s["id"] for s in active_stores))

    best_res: Optional[Dict[str, Any]] = None
    store_ids = [s["id"] for s in active_stores]
    for k in range(1, len(store_ids) + 1):
        for combo in itertools.combinations(store_ids, k):
            res = eval_subset(combo)
            if best_res is None:
                best_res = res
            else:
                cur_key = (-res["found_count"], res["grand_total_tl"], len(res["store_ids"]))
                bst_key = (-best_res["found_count"], best_res["grand_total_tl"], len(best_res["store_ids"]))
                if cur_key < bst_key:
                    best_res = res
    return best_res or eval_subset(())


def build_markdown_report(catalog: Dict[str, Any]) -> str:
    sp = catalog["summary_plans"]
    ho = sp["handout_global_min_tier2"]
    pp = sp["pushpull_global_min_tier2"]
    ho_s = sp["handout_single_best"]
    pp_s = sp["pushpull_single_best"]

    offer_idx: Dict[str, Dict[str, Any]] = {}
    for offers in catalog["offers_by_slot"].values():
        for o in offers:
            offer_idx[f"{o['store_id']}:{o['product_id']}"] = o

    lines = [
        "# ME3021 Canlı Malzeme Stok & En Uygun Fiyat Raporu",
        "",
        f"> **Son Güncelleme:** {catalog['generated_at_tr']}  ",
        "> **Orijinal Referans:** `ME3021 Project Handout.pdf` (`TL081 + L272M + 12V 60RPM + WH148 100K + 2.2 µF Film + 1/4W Metal Film`)  ",
        "> **İnteraktif Web Uygulaması:** [GitHub Pages — Malzeme Bulucu](https://baran1248.github.io/Marmara-Sistem-Dinamik-Proje-2026-27/malzeme-bulucu/)",
        "",
        "## İki Devre Topolojisi Karşılaştırması (Kargo Dahil)",
        "",
        "| Devre Mimarisi | Kapsam | Parça | Kargo | **Genel Toplam** | Alternatif Sayısı | Mağaza |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :--- |",
        f"| **🏛️ Orijinal Proje Devresi (TL081 + L272M)** | {ho['found_count']}/{ho['total_slots']} | {ho['parts_total_tl']:.2f} TL | {ho['shipping_total_tl']:.2f} TL | **{ho['grand_total_tl']:.2f} TL** | {ho['alt_count']} | {', '.join(STORE_MAP[s]['name'] for s in ho['store_ids'])} |",
        f"| **🏛️ Orijinal — En Ucuz Tek Mağaza** | {ho_s['found_count']}/{ho_s['total_slots']} | {ho_s['parts_total_tl']:.2f} TL | {ho_s['shipping_total_tl']:.2f} TL | **{ho_s['grand_total_tl']:.2f} TL** | {ho_s['alt_count']} | {', '.join(STORE_MAP[s]['name'] for s in ho_s['store_ids'])} |",
        f"| **⚡ Alternatif Push-Pull (TL082 + BD139/BD140)** | {pp['found_count']}/{pp['total_slots']} | {pp['parts_total_tl']:.2f} TL | {pp['shipping_total_tl']:.2f} TL | **{pp['grand_total_tl']:.2f} TL** | {pp['alt_count']} | {', '.join(STORE_MAP[s]['name'] for s in pp['store_ids'])} |",
        f"| **⚡ Push-Pull — En Ucuz Tek Mağaza** | {pp_s['found_count']}/{pp_s['total_slots']} | {pp_s['parts_total_tl']:.2f} TL | {pp_s['shipping_total_tl']:.2f} TL | **{pp_s['grand_total_tl']:.2f} TL** | {pp_s['alt_count']} | {', '.join(STORE_MAP[s]['name'] for s in pp_s['store_ids'])} |",
        "",
    ]

    for title, topo, plan in [
        ("🏛️ Orijinal Proje Devresi Sepeti (`TL081 + L272M`)", "handout_l272", ho),
        ("⚡ Alternatif Push-Pull Devresi Sepeti (`TL082 + BD139/BD140`)", "alt_pushpull", pp),
    ]:
        lines.extend([
            f"## {title}",
            "",
            "| # | BOM Parçası | Handout Orijinali | Seçilen Stoktaki Ürün | Durum | Mağaza | Adet (Min) | Tutar | Stok |",
            "| :---: | :--- | :--- | :--- | :---: | :--- | :---: | :---: | :---: |",
        ])
        for idx, slot in enumerate(slots_for_topology(catalog["slots"], topo), 1):
            key = plan["chosen"].get(slot["id"])
            if not key or key not in offer_idx:
                lines.append(f"| {idx} | **{slot['name_tr']}** | {slot['original_spec']} | *Stokta yok* | ❌ Eksik | — | — | 0 |")
                continue
            o = offer_idx[key]
            status = f"⇄ ALT (T{o['tier']})" if o["is_alternative"] else "✅ ORİJİNAL"
            min_note = f" (min {o['min_order']})" if o.get("min_order", 1) > 1 else ""
            qty_txt = f"{o['packs_min']}×{min_note}"
            lines.append(
                f"| {idx} | **{slot['name_tr']}** | {slot['original_spec']} | "
                f"[{o['name']}]({o['url']}) | {status} | {o['store_name']} | "
                f"{qty_txt} | **{o['line_total_min_tl']:.2f} TL** | {o['stock']} |"
            )
        lines.append("")

    lines.extend([
        "---",
        "*Tekrar çalıştırmak için: `python malzeme-bulucu/scraper/fetch_prices.py`*",
    ])
    return "\n".join(lines) + "\n"


def main() -> int:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    ctx = ssl.create_default_context()

    unique_queries = sorted({q for slot in BOM_SLOTS for q in slot["queries"]})
    tasks: List[Tuple[Dict[str, Any], str]] = [(store, q) for store in STORES for q in unique_queries]
    print(f"Taranıyor: {len(STORES)} mağaza × {len(unique_queries)} sorgu = {len(tasks)} HTTP isteği...")

    cache: Dict[Tuple[str, str], List[Dict[str, Any]]] = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        future_map = {pool.submit(fetch_search_page, st, q, ctx): (st["id"], q) for st, q in tasks}
        for fut in concurrent.futures.as_completed(future_map):
            st_id, q = future_map[fut]
            try:
                cache[(st_id, q)] = fut.result()
            except Exception:
                cache[(st_id, q)] = []

    # 1. Aşama: adayları topla (detay sayfası min/step taraması öncesi mağaza başına en fazla 12 aday)
    candidates_by_slot: Dict[str, List[Dict[str, Any]]] = {}
    unique_detail_targets: Dict[Tuple[str, str], str] = {}
    for slot in BOM_SLOTS:
        dedup: Dict[Tuple[str, str], Dict[str, Any]] = {}
        for store in STORES:
            for q in slot["queries"]:
                for prod in cache.get((store["id"], q), []):
                    matched = match_product_to_slot(prod, slot)
                    if not matched or not matched["in_stock"]:
                        continue
                    key = (matched["store_id"], matched["product_id"])
                    prev = dedup.get(key)
                    if prev is None or matched["tier"] < prev["tier"]:
                        dedup[key] = matched

        pre_kept: List[Dict[str, Any]] = []
        for store in STORES:
            st_offers = [o for o in dedup.values() if o["store_id"] == store["id"]]
            st_offers.sort(key=lambda o: (o["line_total_min_tl"], o["tier"], o["price_tl"]))
            chosen_keys = set()
            selected: List[Dict[str, Any]] = []
            for tier in (0, 1, 2):
                for o in [x for x in st_offers if x["tier"] == tier][:3]:
                    k = (o["store_id"], o["product_id"])
                    if k not in chosen_keys:
                        chosen_keys.add(k)
                        selected.append(o)
            for o in st_offers:
                if len(selected) >= 12:
                    break
                k = (o["store_id"], o["product_id"])
                if k not in chosen_keys:
                    chosen_keys.add(k)
                    selected.append(o)
            pre_kept.extend(selected)
            for o in selected:
                unique_detail_targets[(o["store_id"], o["product_id"])] = o["url"]

        candidates_by_slot[slot["id"]] = pre_kept

    # 2. Aşama: benzersiz ürün detay sayfalarından canlı min/step değerlerini çek
    print(f"Detay min/step taranıyor: {len(unique_detail_targets)} benzersiz ürün sayfası...")
    min_step_cache: Dict[Tuple[str, str], Tuple[int, int]] = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as pool:
        f_map = {
            pool.submit(fetch_detail_min_step, url, pid, ctx): (st_id, pid)
            for (st_id, pid), url in unique_detail_targets.items()
        }
        for fut in concurrent.futures.as_completed(f_map):
            key = f_map[fut]
            try:
                min_step_cache[key] = fut.result()
            except Exception:
                min_step_cache[key] = (1, 1)

    min_gt1_count = sum(1 for (mo, _st) in min_step_cache.values() if mo > 1)
    print(f"  min_order > 1 tespit edilen ürün sayısı: {min_gt1_count}")

    # 3. Aşama: gerçek min/step tutarlarını hesapla, stoku yetmeyenleri ele, en iyi 8'i sakla
    offers_by_slot: Dict[str, List[Dict[str, Any]]] = {}
    for slot in BOM_SLOTS:
        recomputed: List[Dict[str, Any]] = []
        for o in candidates_by_slot[slot["id"]]:
            mo, st = min_step_cache.get((o["store_id"], o["product_id"]), (1, 1))
            packs_min = compute_order_units(o["qty_min"], o["pack_size"], mo, st)
            packs_rec = compute_order_units(o["qty_rec"], o["pack_size"], mo, st)
            in_stock_real = o["stock"] >= packs_min
            if not in_stock_real:
                continue
            recomputed.append(
                {
                    **o,
                    "min_order": mo,
                    "order_step": st,
                    "packs_min": packs_min,
                    "packs_rec": packs_rec,
                    "line_total_min_tl": round(packs_min * o["price_tl"], 2),
                    "line_total_rec_tl": round(packs_rec * o["price_tl"], 2),
                    "in_stock": True,
                }
            )

        kept: List[Dict[str, Any]] = []
        for store in STORES:
            st_offers = [o for o in recomputed if o["store_id"] == store["id"]]
            st_offers.sort(key=lambda o: (o["line_total_min_tl"], o["tier"], o["price_tl"]))
            chosen_keys = set()
            selected = []
            for tier in (0, 1, 2):
                for o in [x for x in st_offers if x["tier"] == tier][:2]:
                    k = (o["store_id"], o["product_id"])
                    if k not in chosen_keys:
                        chosen_keys.add(k)
                        selected.append(o)
            for o in st_offers:
                if len(selected) >= 8:
                    break
                k = (o["store_id"], o["product_id"])
                if k not in chosen_keys:
                    chosen_keys.add(k)
                    selected.append(o)
            kept.extend(selected)

        kept.sort(key=lambda o: (o["line_total_min_tl"], o["tier"], o["price_tl"]))
        offers_by_slot[slot["id"]] = kept
        st_count = len({o["store_id"] for o in kept})
        best_txt = f"{kept[0]['line_total_min_tl']:.2f} TL ({kept[0]['store_name']}, min {kept[0]['min_order']})" if kept else "YOK"
        print(f"  [{slot['topology'][:6]:6s}] {slot['id']:13s}: {len(kept):2d} teklif, {st_count} mağaza | En ucuz: {best_txt}")

    cv_path = DATA_DIR / "circuit_verification.json"
    circuit_verification = json.loads(cv_path.read_text(encoding="utf-8")) if cv_path.exists() else {}

    ho_slots = slots_for_topology(BOM_SLOTS, "handout_l272")
    pp_slots = slots_for_topology(BOM_SLOTS, "alt_pushpull")
    summary_plans = {
        "handout_global_min_tier2": optimize_basket(ho_slots, offers_by_slot, STORES, "global", "min", 2),
        "handout_single_best": optimize_basket(ho_slots, offers_by_slot, STORES, "single", "min", 2),
        "handout_parts_only": optimize_basket(ho_slots, offers_by_slot, STORES, "parts_only", "min", 2),
        "pushpull_global_min_tier2": optimize_basket(pp_slots, offers_by_slot, STORES, "global", "min", 2),
        "pushpull_single_best": optimize_basket(pp_slots, offers_by_slot, STORES, "single", "min", 2),
        "pushpull_parts_only": optimize_basket(pp_slots, offers_by_slot, STORES, "parts_only", "min", 2),
    }

    now_utc = dt.datetime.now(dt.timezone.utc)
    now_tr = now_utc + dt.timedelta(hours=3)
    catalog = {
        "schema_version": 2,
        "generated_at_utc": now_utc.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "generated_at_tr": now_tr.strftime("%d.%m.%Y %H:%M (TSİ)"),
        "stores": STORES,
        "slots": BOM_SLOTS,
        "offers_by_slot": offers_by_slot,
        "summary_plans": summary_plans,
        "circuit_verification": circuit_verification,
    }

    json_text = json.dumps(catalog, ensure_ascii=False, indent=2)
    (DATA_DIR / "catalog.json").write_text(json_text, encoding="utf-8")
    (DATA_DIR / "catalog.js").write_text(f"window.__ME3021_CATALOG__ = {json_text};\n", encoding="utf-8")
    (APP_DIR / "RAPOR_CANLI_STOK.md").write_text(build_markdown_report(catalog), encoding="utf-8")

    ho = summary_plans["handout_global_min_tier2"]
    pp = summary_plans["pushpull_global_min_tier2"]
    print(f"\nHANDOUT (TL081+L272M) -> {ho['found_count']}/{ho['total_slots']} | {ho['grand_total_tl']:.2f} TL | Alt: {ho['alt_count']}")
    print(f"PUSH-PULL (TL082+BD)  -> {pp['found_count']}/{pp['total_slots']} | {pp['grand_total_tl']:.2f} TL | Alt: {pp['alt_count']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
