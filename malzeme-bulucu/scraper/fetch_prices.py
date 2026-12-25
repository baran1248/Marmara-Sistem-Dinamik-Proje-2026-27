#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ME3021 Canlı Malzeme Bulucu & Alternatif Parça Optimizatörü.

- 5 Türk elektronik mağazasından (Robotistan, Direnc.net, Motorobit, Robolink Market,
  Arkotek Elektronik) canlı T-Soft PRODUCT_DATA verilerini çeker.
- Güvenlik filtreleri (SMD reddi, kutuplu elektrolitik Cd reddi, voltaj/direnç sınırları)
  uygular.
- Paket adedi algılama ve etkin birim/satır maliyeti hesaplar.
- 2^5 - 1 = 31 mağaza alt kümesinin tamamını tarayarak KARGO DAHİL kesin global
  minimum sepeti, en ucuz tek mağazayı ve kargo hariç en ucuz sepeti bulur.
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
_UNICODE_ESC_RE = re.compile(r"\\u([0-9a-fA-F]{4})")
_PACK_RE = re.compile(
    r"(?:^|[\s(\[/\-])(\d{1,3})\s*(?:['’]?\s*(?:adet|ad\.?|pcs|paket|lı|li|lu|lü))\b",
    re.IGNORECASE,
)


def decode_js_single_quoted(raw: str) -> str:
    """
    JS tek tırnaklı string literal'ini UTF-8 Türkçe karakterleri BOZMADAN çözer.
    Asla .encode().decode('unicode_escape') kullanmaz!
    """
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
    """T-Soft arama sayfasındaki tüm PRODUCT_DATA bloklarını güvenli şekilde ayrıştırır."""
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

        # Para birimi kontrolü: total_sale_price TL olmalı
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
    """
    Sayılabilir parçalar (direnç, kondansatör, diyot, transistör, IC, pot) için
    başlıktan paket adedini çıkarır. Breadboard (830 pin), jumper (40 pin, 30 cm)
    ve motor (120 rpm) için daima 1 döndürür.
    """
    if not countable_pack:
        return 1

    # "50'li", "10 Adet", "25li", "5 Adet Paket"
    matches = []
    for m in _PACK_RE.finditer(name):
        qty = int(m.group(1))
        if 2 <= qty <= 500:
            # Sonrasında volt/ohm/nf/uf/cm/mm/rpm/pin geliyorsa atla
            tail = name[m.end() : m.end() + 10].lower()
            if re.match(r"^\s*(?:v|w|a|ma|ohm|r|k|nf|uf|µf|pf|cm|mm|rpm|pin)\b", tail):
                continue
            matches.append(qty)
    if matches:
        return matches[0]
    return 1


def match_product_to_slot(product: Dict[str, Any], slot: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """Ürünü BOM slotunun global reddetme ve Tier 0/1/2 varyant kurallarıyla eşleştirir."""
    name = product["name"]
    name_norm = name.replace("µ", "u").replace("Ω", " ohm")

    # Global reddetme kuralları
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

        return {
            **product,
            "slot_id": slot["id"],
            "variant_id": variant["id"],
            "variant_label": variant["label_tr"],
            "tier": int(variant["tier"]),
            "is_alternative": int(variant["tier"]) > 0,
            "pack_size": pack_size,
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


def fetch_search_page(store: Dict[str, Any], query: str, ctx: ssl.SSLContext, timeout: int = 14) -> List[Dict[str, Any]]:
    url = store["search_url"].format(query=urllib.parse.quote_plus(query))
    for attempt in range(2):
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=timeout, context=ctx) as resp:
                raw = resp.read()
                html = raw.decode("utf-8", errors="ignore")
                return parse_product_data(html, store)
        except Exception:
            if attempt == 1:
                return []
    return []


def optimize_basket(
    slots: List[Dict[str, Any]],
    offers_by_slot: Dict[str, List[Dict[str, Any]]],
    stores: List[Dict[str, Any]],
    mode: str = "global",
    qty_mode: str = "min",
    max_tier: int = 2,
    allowed_store_ids: Optional[List[str]] = None,
) -> Dict[str, Any]:
    """
    2^N - 1 tüm mağaza alt kümelerini tarayarak kesin global optimum sepeti hesaplar.

    mode:
      - "global": kargo dahil en ucuz toplam (en yüksek stok kapsamı öncelikli)
      - "single": tek mağazadan (|S|=1) kargo dahil en ucuz
      - "parts_only": kargo hariç parça toplamı en ucuz
    """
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
            # En ucuz satır tutarı; eşitlikte daha düşük tier (orijinale daha yakın) kazanır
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
        subsets = [(s["id"],) for s in active_stores]
        results = [eval_subset(sub) for sub in subsets]
        results.sort(key=lambda r: (-r["found_count"], r["grand_total_tl"]))
        return results[0] if results else eval_subset(())

    if mode == "parts_only":
        full_sub = tuple(s["id"] for s in active_stores)
        return eval_subset(full_sub)

    # Exact global 2^N - 1 search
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
    opt = catalog["summary_plans"]["global_min_tier2"]
    single = catalog["summary_plans"]["single_store_best_min_tier2"]
    parts = catalog["summary_plans"]["parts_only_min_tier2"]
    offer_idx: Dict[str, Dict[str, Any]] = {}
    for sid, offers in catalog["offers_by_slot"].items():
        for o in offers:
            offer_idx[f"{o['store_id']}:{o['product_id']}"] = o

    lines = [
        "# ME3021 Canlı Malzeme Stok & En Uygun Fiyat Raporu",
        "",
        f"> **Son Güncelleme:** {catalog['generated_at_tr']}  ",
        f"> **Taranan Mağazalar:** Robotistan, Direnc.net, Motorobit, Robolink Market, Arkotek Elektronik  ",
        "> **İnteraktif Web Uygulaması:** [GitHub Pages — Malzeme Bulucu](https://baran1248.github.io/Marmara-Sistem-Dinamik-Proje-2026-27/malzeme-bulucu/)",
        "",
        "## Özet Optimizasyon Sonuçları (Proje Minimumu, Tüm Uyumlu Alternatifler)",
        "",
        "| Strateji | Kapsam | Parça Toplamı | Kargo | **Genel Toplam** | Alternatif | Mağaza Sayısı |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: |",
        f"| **En Ucuz Toplam (Kargo Dahil)** | {opt['found_count']}/{opt['total_slots']} | {opt['parts_total_tl']:.2f} TL | {opt['shipping_total_tl']:.2f} TL | **{opt['grand_total_tl']:.2f} TL** | {opt['alt_count']} | {len(opt['store_ids'])} ({', '.join(STORE_MAP[s]['name'] for s in opt['store_ids'])}) |",
        f"| **En Ucuz Tek Mağaza** | {single['found_count']}/{single['total_slots']} | {single['parts_total_tl']:.2f} TL | {single['shipping_total_tl']:.2f} TL | **{single['grand_total_tl']:.2f} TL** | {single['alt_count']} | 1 ({', '.join(STORE_MAP[s]['name'] for s in single['store_ids'])}) |",
        f"| **Parça Bazlı En Ucuz (Kargo Hariç)** | {parts['found_count']}/{parts['total_slots']} | {parts['parts_total_tl']:.2f} TL | {parts['shipping_total_tl']:.2f} TL | {parts['grand_total_tl']:.2f} TL | {parts['alt_count']} | {len(parts['store_ids'])} |",
        "",
        "## Seçilen En Uygun Sepet (Kargo Dahil Global Optimum)",
        "",
        "| # | BOM Parçası | Orijinal Referans | Seçilen Stoktaki Ürün | Durum | Mağaza | Adet/Paket | Tutar | Stok |",
        "| :---: | :--- | :--- | :--- | :---: | :--- | :---: | :---: | :---: |",
    ]

    alt_notes = []
    for slot in catalog["slots"]:
        key = opt["chosen"].get(slot["id"])
        if not key or key not in offer_idx:
            lines.append(f"| {slot['order']} | **{slot['name_tr']}** | {slot['original_spec']} | *Stokta bulunamadı* | ❌ Eksik | — | — | — | 0 |")
            continue
        o = offer_idx[key]
        status = f"⇄ ALTERNATİF (T{o['tier']})" if o["is_alternative"] else "✅ ORİJİNAL"
        pkg = f"{o['packs_min']}× ({o['pack_size']}'li)" if o["pack_size"] > 1 else f"{o['packs_min']} ad."
        lines.append(
            f"| {slot['order']} | **{slot['name_tr']}** | {slot['original_spec']} | "
            f"[{o['name']}]({o['url']}) | {status} | {o['store_name']} | {pkg} | "
            f"**{o['line_total_min_tl']:.2f} TL** | {o['stock']} |"
        )
        if o["is_alternative"]:
            alt_notes.append((slot, o))

    if alt_notes:
        lines.extend(["", "## ⇄ Alternatif Parça Değişim Notları", ""])
        for slot, o in alt_notes:
            lines.append(f"- **{slot['name_tr']}:** Orijinali `{slot['original_spec']}` → Yerine **`{o['name']}`** ({o['store_name']}, {o['variant_label']}).")
            lines.append(f"  - {o['replacement_note_tr']}")
            if o["pinout_warning_tr"]:
                lines.append(f"  - ⚠️ **{o['pinout_warning_tr']}**")

    lines.extend([
        "",
        "---",
        "*Kargo ücretleri varsayılan/doğrulanan değerlerdir; interaktif web uygulamasında istediğiniz gibi düzenleyebilirsiniz.*  ",
        "*Tekrar çalıştırmak için: `python malzeme-bulucu/scraper/fetch_prices.py`*",
    ])
    return "\n".join(lines) + "\n"


def main() -> int:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    ctx = ssl.create_default_context()

    # Benzersiz (store_id, query) çiftlerini topla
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

    offers_by_slot: Dict[str, List[Dict[str, Any]]] = {}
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

        # Her (slot, mağaza) için her tier'dan en ucuzlarını ve genel en ucuz 8'ini sakla
        kept: List[Dict[str, Any]] = []
        for store in STORES:
            st_offers = [o for o in dedup.values() if o["store_id"] == store["id"]]
            st_offers.sort(key=lambda o: (o["line_total_min_tl"], o["tier"], o["price_tl"]))
            chosen_keys = set()
            selected: List[Dict[str, Any]] = []
            # Her tier'dan en ucuz 2'şer teklifi garantile
            for tier in (0, 1, 2):
                tier_items = [o for o in st_offers if o["tier"] == tier][:2]
                for o in tier_items:
                    k = (o["store_id"], o["product_id"])
                    if k not in chosen_keys:
                        chosen_keys.add(k)
                        selected.append(o)
            # Kalan kontenjanı en ucuzlardan doldur (toplam max 8)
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
        best_txt = f"{kept[0]['line_total_min_tl']:.2f} TL ({kept[0]['store_name']})" if kept else "YOK"
        print(f"  [{slot['order']:02d}] {slot['id']:12s}: {len(kept):2d} teklif, {st_count} mağaza | En ucuz: {best_txt}")

    # Devre doğrulama dosyasını varsa göm
    cv_path = DATA_DIR / "circuit_verification.json"
    circuit_verification = {}
    if cv_path.exists():
        circuit_verification = json.loads(cv_path.read_text(encoding="utf-8"))

    # Ön hesaplı özet planlar
    summary_plans = {
        "global_min_tier2": optimize_basket(BOM_SLOTS, offers_by_slot, STORES, "global", "min", 2),
        "global_min_tier1": optimize_basket(BOM_SLOTS, offers_by_slot, STORES, "global", "min", 1),
        "global_min_tier0": optimize_basket(BOM_SLOTS, offers_by_slot, STORES, "global", "min", 0),
        "single_store_best_min_tier2": optimize_basket(BOM_SLOTS, offers_by_slot, STORES, "single", "min", 2),
        "parts_only_min_tier2": optimize_basket(BOM_SLOTS, offers_by_slot, STORES, "parts_only", "min", 2),
        "global_rec_tier2": optimize_basket(BOM_SLOTS, offers_by_slot, STORES, "global", "rec", 2),
    }

    now_utc = dt.datetime.now(dt.timezone.utc)
    now_tr = now_utc + dt.timedelta(hours=3)
    catalog = {
        "schema_version": 1,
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

    g = summary_plans["global_min_tier2"]
    print(f"\nTAMAMLANDI -> Kapsam: {g['found_count']}/{g['total_slots']} | "
          f"Parça: {g['parts_total_tl']:.2f} TL + Kargo: {g['shipping_total_tl']:.2f} TL = "
          f"{g['grand_total_tl']:.2f} TL | Alternatif: {g['alt_count']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
