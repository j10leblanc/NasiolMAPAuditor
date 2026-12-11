import os
import re
import json
from datetime import datetime
from zoneinfo import ZoneInfo
from urllib.parse import urljoin
import requests
from bs4 import BeautifulSoup

PRODUCTS = [
    {"name": "NL272", "sku": "NR001", "msrp": 533.00, "keywords": ["nl272", "nl 272"]},
    {"name": "ZR53", "sku": "NR002", "msrp": 126.00, "keywords": ["zr53", "zr 53"]},
    {"name": "XR03", "sku": "NR004", "msrp": 94.50, "keywords": ["xr03", "xr 03", "xro3", "xr o3"]},
    {"name": "F2 MetalCoat", "sku": "NR006", "msrp": 44.90, "keywords": ["metalcoat f2", "f2 metalcoat", "metal coat f2"]},
    {"name": "RapidShine", "sku": "NR068", "msrp": 27.90, "keywords": ["rapidshine", "rapid shine"]},
    {"name": "CabinCare", "sku": "NR014", "msrp": 37.50, "keywords": ["cabincare", "cabin care"]},
    {"name": "CabinShine", "sku": "NR018", "msrp": 15.00, "keywords": ["cabinshine", "cabin shine"]}
]

STORES = [
    {"name": "Car Supplies Warehouse", "base": "https://www.carsupplieswarehouse.com", "urls": ["https://www.carsupplieswarehouse.com/collections/nasiol"]},
    {"name": "The Ceramic Coating Guys", "base": "https://shoptccg.com", "urls": ["https://www.shoptccg.com/collections/ceramic-and-nano-coatings-for-automobile-care"]},
    {"name": "Supreme DA Superstore", "base": "https://supremedetailingsuperstore.com/", "urls": ["https://supremedetailingsuperstore.com/collections/coatings"]},
    {"name": "Professional Cleaning Supply", "base": "https://www.shopatpcs.com", "urls": ["https://shopatpcs.com/product-category/auto-detail-supplies/coatings-auto-detail-supplies/"]},
    {"name": "Grand Junction Detail Supply", "base": "https://imagefxgj.com", "urls": ["https://imagefxgj.com/p/nasiol/"]},
    {"name": "SNS Auto Supply", "base": "https://snsautosupply.com/", "urls": ["https://snsautosupply.com/collections/coatings?filter.p.vendor=Nasiol"]},
    {"name": "Shining Way", "base": "https://shiningwayonline.com/", "urls": ["https://shiningwayonline.com/collections/all"]},
    {"name": "The Refinery Detail Supply House", "base": "https://refineryds.com/", "urls": ["https://refineryds.com/collections/nasiol"]},
    {"name": "Super Detail", "base": "https://www.superdetail.com/", "urls": ["https://www.superdetail.com/collections/nasiol"]},
    {
        "name": "Autoality Incorporated",
        "base": "https://www.autoality.com",
        "urls": [
            "https://www.autoality.com/store/pc/Nasiol-NL272-50-ml-459p9057.htm",
            "https://www.autoality.com/store/pc/Nasiol-ZR53-50-ml-459p9050.htm",
            "https://www.autoality.com/store/pc/Nasiol-XR03-50-ml-459p9051.htm",
            "https://www.autoality.com/store/pc/Nasiol-F2-MetalCoat-50-ml-459p9065.htm",
            "https://www.autoality.com/store/pc/Nasiol-Rapid-Shine-500-ml-459p9297.htm",
            "https://www.autoality.com/store/pc/Nasiol-CabinCare-500-ml-459p9084.htm"
        ]
    },
    {
        "name": "Turco Auto Detailing",
        "base": "https://www.turcoautodetailing.com",
        "urls": ["https://www.turcoautodetailing.com/online-store"]
    },
    {
        "name": "BCI Supply",
        "base": "https://bcisupply.com",
        "urls": [
            "https://bcisupply.com/Nasiol-CabinCare-500mL_p_2096.html",
            "https://bcisupply.com/Nasiol-XR03-Nano-Ceramic-Coating-Kit-50mL_p_2092.html",
            "https://bcisupply.com/Nasiol-ZR53-Nano-Layer-Ceramic-Coating-Kit-50mL_p_2090.html",
            "https://bcisupply.com/Nasiol-RapidShine-500mL_p_2103.html",
            "https://bcisupply.com/Nasiol-NL272-Nano-Layer-Ceramic-Coating-Kit-50mL_p_2093.html",
            "https://bcisupply.com/Nasiol-MetalCoat-50mL_p_2094.html"
        ]
    },
    {
        "name": "Eagle Sales",
        "base": "https://eaglesalesusa.com",
        "urls": [
            "https://eaglesalesusa.com/nasiol-nl272.html",
            "https://eaglesalesusa.com/nasiol-zr53.html",
            "https://eaglesalesusa.com/nasiol-XR03.html",
            "https://eaglesalesusa.com/nasiol-metalcoat-f2.html",
            "https://eaglesalesusa.com/nasiol-rapidshine.html",
            "https://eaglesalesusa.com/nasiol-cabincare.html"
        ]
    },
    {
        "name": "ACP Detail Supplies",
        "base": "https://www.acpdetail.com",
        "urls": [
            "https://www.acpdetail.com/nas151145-nasiol-nl272-2021-50ml",
            "https://www.acpdetail.com/nas151129-nasiol-zr53-2021-50ml",
            "https://www.acpdetail.com/nas151140-nasiol-xr03-50ml",
            "https://www.acpdetail.com/nas151148-nasiol-metalcoat-f2-2021-50ml",
            "https://www.acpdetail.com/nas152042-nasiol-rapidshine-500-ml",
            "https://www.acpdetail.com/nas151153-nasiol-cabincare-2021-500ml"
        ]
    },
    {
        "name": "Peak Distributing",
        "base": "https://peakdistributingia.com",
        "urls": [
            "https://peakdistributingia.com/collections/nasiol/products/zr53-nano-ceramic-coating",
            "https://peakdistributingia.com/collections/nasiol/products/xro3-nano-ceramic-coating",
            "https://peakdistributingia.com/collections/nasiol/products/metal-coat-f2-spray-on-nano-ceramic-coating",
            "https://peakdistributingia.com/collections/nasiol/products/rapidshine-quick-detailing-spray",
            "https://peakdistributingia.com/collections/nasiol/products/cabincare-nano-coating"
        ]
    },
]

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
}

DIRECT_PRODUCT_MARKERS = (
    "459p",
    "/products/",
    "/online-store/",
    "_p_",
    "eaglesalesusa.com/nasiol-",
    "/nas15",
)

def fetch_html(url):
    try:
        r = requests.get(url, headers=HEADERS, timeout=15)
        r.raise_for_status()
        return r.text
    except Exception as e:
        print(f"Failed to fetch {url}: {e}")
        return None

def extract_lowest_price(text):
    matches = re.findall(r"\$\s*([0-9]{1,4}(?:,[0-9]{3})*\.[0-9]{2})", text)
    prices = [float(m.replace(",", "")) for m in matches]
    valid_prices = [p for p in prices if p > 1.0]
    return min(valid_prices) if valid_prices else None

def extract_single_page_price(soup, url=""):
    raw_html = str(soup)

    # 1. Check meta itemprop="price" or OpenGraph price tags (common on Ecwid, Shift4Shop, BigCommerce)
    for selector, attr in [
        ("meta[itemprop='price']", "content"),
        ("meta[property='product:price:amount']", "content"),
        ("meta[property='og:price:amount']", "content"),
    ]:
        tag = soup.select_one(selector)
        if tag and tag.get(attr):
            try:
                val = float(str(tag[attr]).replace(",", "").strip())
                if val > 1.0:
                    return val
            except ValueError:
                pass

    # 2. Check JSON-LD offers on single product pages
    for script in soup.find_all("script", type="application/ld+json"):
        try:
            data = json.loads(script.string or "")
        except Exception:
            continue
        items = data if isinstance(data, list) else [data]
        for entry in items:
            if not isinstance(entry, dict):
                continue
            for node in entry.get("@graph", [entry]):
                if not isinstance(node, dict):
                    continue
                offers = node.get("offers", {})
                if isinstance(offers, list) and offers:
                    offers = offers[0]
                if isinstance(offers, dict):
                    raw_price = offers.get("price") or offers.get("lowPrice")
                    try:
                        val = float(str(raw_price).replace(",", ""))
                        if val > 1.0:
                            return val
                    except (TypeError, ValueError):
                        pass

    # 3. Ecwid / Wix JavaScript payload fallback (scans raw code for hidden JSON prices)
    if "turcoautodetailing" in url or "ecwid" in raw_html.lower():
        # Matches formats like: "price": 94.50, \"price\":126, price: 94.5, defaultPrice": 126
        matches = re.findall(r'(?i)(?:price|defaultPrice|salePrice)\\?["\']?\s*[:=]\s*\\?["\']?(\d+(?:\.\d{1,2})?)', raw_html)
        valid = [float(m) for m in matches if float(m) > 1.0]
        if valid:
            return min(valid)

    # 4. Fallback to main product container text
    main_area = soup.select_one("#pcMainArea, .pcShowProduct, .ecwid-productBrowser, .product-details, main, body")
    if main_area:
        text_price = extract_lowest_price(main_area.get_text(" ", strip=True))
        if text_price:
            return text_price
            
    # 5. Final fallback: regex entire raw HTML for standard dollar patterns
    return extract_lowest_price(raw_html)

def match_product(text):
    clean = " ".join(text.lower().split())
    for p in PRODUCTS:
        if any(kw in clean for kw in p["keywords"]):
            return p
    return None

def record_item(all_results, seen, store_name, prod, price, item_url):
    key = f"{store_name}|{prod['name']}|{price}"
    if key in seen:
        return False
    seen.add(key)

    map_price = round(prod["msrp"] * 0.85, 2)
    diff = round(price - map_price, 2)
    is_violation = price < map_price

    all_results.append({
        "store": store_name,
        "product": prod["name"],
        "sku": prod["sku"],
        "msrp": prod["msrp"],
        "map": map_price,
        "advertised": round(price, 2),
        "diff": diff,
        "pct": round(diff / map_price * 100, 2) if map_price else 0.0,
        "isViolation": is_violation,
        "error": False,
        "note": "",
        "url": item_url
    })
    return is_violation


def error_row(store_name, note, url):
    return {
        "store": store_name, "product": "", "sku": "",
        "msrp": None, "map": None, "advertised": None, "diff": None, "pct": None,
        "isViolation": False, "error": True, "note": note, "url": url
    }

def parse_json_ld(soup, store_name, base_url, page_url, all_results, seen):
    added = 0
    violations = 0
    for script in soup.find_all("script", type="application/ld+json"):
        try:
            data = json.loads(script.string or "")
        except Exception:
            continue

        items = data if isinstance(data, list) else [data]
        for entry in items:
            if not isinstance(entry, dict):
                continue
            graph = entry.get("@graph", [entry])
            for node in graph:
                if not isinstance(node, dict):
                    continue
                name = str(node.get("name", ""))
                prod = match_product(name)
                if not prod:
                    continue
                offers = node.get("offers", {})
                if isinstance(offers, list) and offers:
                    offers = offers[0]
                if isinstance(offers, dict):
                    raw_price = offers.get("price") or offers.get("lowPrice")
                    try:
                        price = float(str(raw_price).replace(",", ""))
                    except (TypeError, ValueError):
                        continue
                    if price > 1.0:
                        item_url = urljoin(base_url, str(node.get("url") or offers.get("url") or page_url))
                        before = len(seen)
                        viol = record_item(all_results, seen, store_name, prod, price, item_url)
                        if len(seen) > before:
                            added += 1
                            if viol:
                                violations += 1
    return added, violations

def main():
    all_results = []
    violation_count = 0
    success_count = 0

    for store in STORES:
        store_match = 0
        seen = set()

        for url in store["urls"]:
            html = fetch_html(url)
            if not html:
                all_results.append(error_row(store["name"], "Store blocked automated check", url))
                continue

            soup = BeautifulSoup(html, "html.parser")

            # Direct product page check
            url_prod = match_product(url.replace("-", " ").replace("_", " "))
            if url_prod and any(m in url for m in DIRECT_PRODUCT_MARKERS):
                price = extract_single_page_price(soup, url)
                if price:
                    before = len(seen)
                    viol = record_item(all_results, seen, store["name"], url_prod, price, url)
                    if len(seen) > before:
                        store_match += 1
                        success_count += 1
                        if viol:
                            violation_count += 1
                continue

            # Collection / category page grid parsing
            blocks = soup.select(
                ".product-card, .grid-product, .product-item, .product, "
                ".product-container, .productBlockContainer, .grid-item, "
                ".pcShowProduct, .pcShowProductsGrid, td[valign='top'], "
                "[data-hook='product-item-root'], .sqs-block-product, "
                "article, li, tr"
            )
            for block in blocks:
                text = block.get_text(" ", strip=True)
                prod = match_product(text)
                if not prod:
                    continue
                price = extract_lowest_price(text)
                if not price:
                    continue

                link = block.find("a", href=True)
                item_url = urljoin(store["base"], link["href"]) if link else url
                before = len(seen)
                viol = record_item(all_results, seen, store["name"], prod, price, item_url)
                if len(seen) > before:
                    store_match += 1
                    success_count += 1
                    if viol:
                        violation_count += 1

            # Fallback: JSON-LD structured product schema
            if store_match == 0:
                ld_added, ld_viol = parse_json_ld(soup, store["name"], store["base"], url, all_results, seen)
                store_match += ld_added
                success_count += ld_added
                violation_count += ld_viol

        if store_match == 0 and not any(r["store"] == store["name"] for r in all_results):
            all_results.append(error_row(store["name"], "No pricing data parsed on page", store["urls"][0]))

    # Sort violations to the top (worst first), then OK rows, CHECK LINK rows at the bottom
    all_results.sort(key=lambda x: (not x["isViolation"], x["error"], x["pct"] if x["pct"] is not None else 0))

    now = datetime.now(ZoneInfo("America/Chicago"))
    with open("index.html", "w", encoding="utf-8") as f:
        f.write(render_html(all_results, now))


def render_html(results, now):
    """Build the report page. Data is embedded as JSON; the page renders it client-side."""
    payload = {
        "generated": now.strftime("%B %d, %Y at %I:%M %p %Z").replace(" 0", " "),
        "generatedIso": now.isoformat(),
        "mapDiscountPct": 15,
        "rows": results,
    }
    data_json = json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")
    return HTML_TEMPLATE.replace("__AUDIT_DATA__", data_json).replace("__GENERATED__", payload["generated"])


HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="robots" content="noindex">
<title>Nasiol MAP Compliance Report</title>
<style>
  :root {
    --bg: #f3f5f8; --surface: #ffffff; --surface-2: #f8fafc; --border: #e2e8f0; --border-strong: #cbd5e1;
    --ink: #0f172a; --text: #1e293b; --muted: #64748b; --faint: #94a3b8;
    --head: #0b1f1a; --head-text: #e6f2ee; --head-muted: #8fb3a8; --accent: #0f766e; --accent-soft: #ccfbf1;
    --red: #b42318; --red-bg: #fef3f2; --red-line: #fecdca;
    --green: #067647; --green-bg: #ecfdf3; --green-line: #abefc6;
    --amber: #b54708; --amber-bg: #fffaeb; --amber-line: #fedf89;
    --radius: 10px; --shadow: 0 1px 2px rgba(15,23,42,.05), 0 1px 3px rgba(15,23,42,.06);
  }
  @media (prefers-color-scheme: dark) {
    :root {
      --bg: #0b1210; --surface: #111a17; --surface-2: #0f1714; --border: #1f2d28; --border-strong: #2c3f38;
      --ink: #f1f5f4; --text: #dbe5e1; --muted: #8fa39c; --faint: #5f736c;
      --head: #07100d; --accent: #2dd4bf; --accent-soft: #0f2f2a;
      --red: #f97066; --red-bg: #2a1413; --red-line: #55221e;
      --green: #47cd89; --green-bg: #0f2419; --green-line: #1d4a33;
      --amber: #fdb022; --amber-bg: #2a1f0b; --amber-line: #4e3a12;
      --shadow: none;
    }
  }
  * { box-sizing: border-box; }
  html { -webkit-text-size-adjust: 100%; }
  body { margin: 0; background: var(--bg); color: var(--text); font: 14px/1.5 -apple-system, BlinkMacSystemFont, "Segoe UI", Inter, Roboto, "Helvetica Neue", Arial, sans-serif; }
  .num, td.n, th.n { font-variant-numeric: tabular-nums; }
  .wrap { max-width: 1240px; margin: 0 auto; padding: 0 24px; }

  /* Header */
  .masthead { background: var(--head); color: var(--head-text); padding: 28px 0 72px; }
  .masthead .wrap { display: flex; flex-wrap: wrap; align-items: flex-end; justify-content: space-between; gap: 16px; }
  .eyebrow { font-size: 12px; letter-spacing: .08em; text-transform: uppercase; color: var(--head-muted); font-weight: 600; }
  h1 { margin: 6px 0 4px; font-size: 26px; line-height: 1.2; font-weight: 650; color: #fff; letter-spacing: -.01em; }
  .masthead .lede { color: var(--head-muted); margin: 0; }
  .stamp { text-align: right; font-size: 13px; color: var(--head-muted); }
  .stamp strong { display: block; color: #fff; font-size: 14px; font-weight: 600; }
  .live { display: inline-flex; align-items: center; gap: 6px; }
  .live::before { content: ""; width: 7px; height: 7px; border-radius: 50%; background: #34d399; box-shadow: 0 0 0 3px rgba(52,211,153,.18); }

  main.wrap { margin-top: -48px; padding-bottom: 48px; }
  .card { background: var(--surface); border: 1px solid var(--border); border-radius: var(--radius); box-shadow: var(--shadow); }

  /* KPIs */
  .kpis { display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px; }
  .kpi { padding: 16px 18px; position: relative; overflow: hidden; cursor: pointer; text-align: left; font: inherit; color: inherit; transition: border-color .15s, transform .15s; }
  .kpi:hover { border-color: var(--border-strong); }
  .kpi[aria-pressed="true"] { border-color: currentColor; }
  .kpi::before { content: ""; position: absolute; inset: 0 auto 0 0; width: 4px; background: var(--k, var(--accent)); }
  .kpi .label { font-size: 12px; font-weight: 600; color: var(--muted); text-transform: uppercase; letter-spacing: .05em; }
  .kpi .value { font-size: 30px; font-weight: 650; color: var(--ink); line-height: 1.15; margin-top: 4px; }
  .kpi .hint { font-size: 12.5px; color: var(--muted); margin-top: 2px; }
  .kpi.red { --k: var(--red); } .kpi.red .value { color: var(--red); }
  .kpi.green { --k: var(--green); }
  .kpi.amber { --k: var(--amber); }
  .kpi.neutral { --k: var(--accent); cursor: default; }

  /* Sections */
  .section { margin-top: 18px; }
  .section-head { display: flex; align-items: baseline; justify-content: space-between; gap: 12px; padding: 16px 18px 0; }
  h2 { margin: 0; font-size: 15px; font-weight: 650; color: var(--ink); }
  .section-head .note { font-size: 12.5px; color: var(--muted); }

  /* Retailer summary */
  .retailers { display: grid; grid-template-columns: repeat(auto-fill, minmax(330px, 1fr)); gap: 4px 28px; padding: 12px 18px 16px; }
  .retailer { display: grid; grid-template-columns: 1fr auto; gap: 4px 10px; padding: 8px 8px; margin: 0 -8px; border-radius: 8px; cursor: pointer; border: 1px solid transparent; background: none; text-align: left; font: inherit; color: inherit; }
  .retailer:hover { background: var(--surface-2); }
  .retailer.active { background: var(--surface-2); border-color: var(--border-strong); }
  .retailer .name { font-weight: 550; color: var(--ink); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
  .retailer .count { font-size: 12.5px; color: var(--muted); white-space: nowrap; }
  .retailer .count b { color: var(--red); font-weight: 650; }
  .retailer .count b.zero { color: var(--green); }
  .bar { grid-column: 1 / -1; display: flex; height: 6px; border-radius: 99px; overflow: hidden; background: var(--border); }
  .bar span { display: block; height: 100%; }
  .bar .v { background: var(--red); } .bar .o { background: var(--green); } .bar .e { background: var(--amber); }

  /* Toolbar */
  .toolbar { display: flex; flex-wrap: wrap; gap: 10px; align-items: center; padding: 14px 18px; border-bottom: 1px solid var(--border); }
  .seg { display: inline-flex; background: var(--surface-2); border: 1px solid var(--border); border-radius: 8px; padding: 3px; }
  .seg button { font: inherit; font-size: 13px; border: 0; background: none; color: var(--muted); padding: 5px 11px; border-radius: 6px; cursor: pointer; white-space: nowrap; }
  .seg button:hover { color: var(--ink); }
  .seg button[aria-pressed="true"] { background: var(--surface); color: var(--ink); font-weight: 600; box-shadow: 0 1px 2px rgba(15,23,42,.1); }
  .seg .c { font-size: 11.5px; color: var(--faint); margin-left: 4px; }
  .field { font: inherit; font-size: 13px; color: var(--text); background: var(--surface); border: 1px solid var(--border-strong); border-radius: 8px; padding: 6px 10px; height: 34px; }
  .field:focus, .seg button:focus-visible, .btn:focus-visible, th button:focus-visible { outline: 2px solid var(--accent); outline-offset: 1px; }
  input.field { width: 220px; }
  .spacer { flex: 1; }
  .btn { font: inherit; font-size: 13px; font-weight: 550; color: var(--text); background: var(--surface); border: 1px solid var(--border-strong); border-radius: 8px; padding: 0 12px; height: 34px; cursor: pointer; }
  .btn:hover { background: var(--surface-2); }
  .shown { font-size: 12.5px; color: var(--muted); }

  /* Table */
  .table-wrap { overflow-x: auto; }
  table { width: 100%; border-collapse: separate; border-spacing: 0; }
  thead th { position: sticky; top: 0; z-index: 1; background: var(--surface-2); border-bottom: 1px solid var(--border); padding: 0; text-align: left; font-size: 11.5px; text-transform: uppercase; letter-spacing: .05em; color: var(--muted); font-weight: 600; white-space: nowrap; }
  th button { all: unset; display: flex; align-items: center; gap: 4px; padding: 10px 14px; cursor: pointer; width: 100%; box-sizing: border-box; }
  th.n button { justify-content: flex-end; }
  th button:hover { color: var(--ink); }
  th button::after { content: "↕"; opacity: .35; font-size: 11px; }
  th[aria-sort="ascending"] button::after { content: "↑"; opacity: 1; }
  th[aria-sort="descending"] button::after { content: "↓"; opacity: 1; }
  th[aria-sort] button { color: var(--ink); }
  td { padding: 11px 14px; border-bottom: 1px solid var(--border); vertical-align: middle; white-space: nowrap; }
  td.n, th.n { text-align: right; }
  tbody tr:last-child td { border-bottom: 0; }
  tbody tr:hover td { background: var(--surface-2); }
  tr.is-v td { background: var(--red-bg); }
  tr.is-v:hover td { background: var(--red-bg); filter: brightness(.985); }
  tr.is-v td:first-child { box-shadow: inset 3px 0 0 var(--red); }
  tr.is-e td:first-child { box-shadow: inset 3px 0 0 var(--amber); }
  td.store { font-weight: 550; color: var(--ink); }
  td.prod a { color: var(--accent); text-decoration: none; font-weight: 550; }
  td.prod a:hover { text-decoration: underline; }
  td.prod .ext { font-size: 11px; opacity: .6; margin-left: 3px; }
  .sku { font: 12px ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; color: var(--muted); }
  td.adv { font-weight: 650; color: var(--ink); }
  .neg { color: var(--red); font-weight: 600; }
  .pos { color: var(--green); }
  .dim { color: var(--faint); }
  .note-cell { color: var(--muted); font-style: italic; }
  .pill { display: inline-flex; align-items: center; gap: 6px; font-size: 12px; font-weight: 600; padding: 3px 9px; border-radius: 99px; border: 1px solid; }
  .pill::before { content: ""; width: 6px; height: 6px; border-radius: 50%; background: currentColor; }
  .pill.v { color: var(--red); background: var(--red-bg); border-color: var(--red-line); }
  .pill.o { color: var(--green); background: var(--green-bg); border-color: var(--green-line); }
  .pill.e { color: var(--amber); background: var(--amber-bg); border-color: var(--amber-line); }
  .empty { padding: 40px 18px; text-align: center; color: var(--muted); }

  footer { margin-top: 22px; font-size: 12.5px; color: var(--muted); display: flex; flex-wrap: wrap; justify-content: space-between; gap: 8px; }

  @media (max-width: 900px) {
    .kpis { grid-template-columns: repeat(2, 1fr); }
    .stamp { text-align: left; }
    input.field { width: 100%; }
    .toolbar > * { flex: 1 1 auto; }
    .spacer { display: none; }
    .section-head { flex-direction: column; gap: 2px; }
    .retailers { grid-template-columns: 1fr; }
  }
  @media print {
    body { background: #fff; font-size: 11px; }
    .masthead { background: #fff; color: #000; padding: 0 0 12px; border-bottom: 2px solid #000; }
    h1, .stamp strong { color: #000; } .eyebrow, .lede, .stamp { color: #444; }
    main { margin-top: 12px; }
    .toolbar, .retailers-card, .live::before, .kpi::before { display: none !important; }
    .card { box-shadow: none; }
    thead th { position: static; }
    td { padding: 5px 8px; }
  }
</style>
</head>
<body>
<header class="masthead">
  <div class="wrap">
    <div>
      <div class="eyebrow">Nasiol &middot; Pricing compliance</div>
      <h1>MAP Compliance Report</h1>
      <p class="lede">Advertised retail prices checked against Minimum Advertised Price (MSRP less <span id="mapPct">15</span>%).</p>
    </div>
    <div class="stamp">
      <span class="live">Last checked</span>
      <strong>__GENERATED__</strong>
      Refreshed automatically each morning
    </div>
  </div>
</header>

<main class="wrap">
  <section class="kpis" aria-label="Summary">
    <button class="card kpi red" data-filter="violation" aria-pressed="false">
      <div class="label">Below MAP</div><div class="value num" id="kV">0</div><div class="hint" id="kVh"></div>
    </button>
    <button class="card kpi green" data-filter="ok" aria-pressed="false">
      <div class="label">Compliant</div><div class="value num" id="kO">0</div><div class="hint" id="kOh"></div>
    </button>
    <button class="card kpi amber" data-filter="error" aria-pressed="false">
      <div class="label">Needs manual check</div><div class="value num" id="kE">0</div><div class="hint">Page blocked or not parsed</div>
    </button>
    <div class="card kpi neutral">
      <div class="label">Retailers in violation</div><div class="value num" id="kR">0</div><div class="hint" id="kRh"></div>
    </div>
  </section>

  <section class="card section retailers-card">
    <div class="section-head">
      <h2>By retailer</h2>
      <span class="note">Click a retailer to filter the listings below</span>
    </div>
    <div class="retailers" id="retailers"></div>
  </section>

  <section class="card section">
    <div class="toolbar">
      <div class="seg" role="group" aria-label="Status filter" id="seg">
        <button data-filter="all" aria-pressed="true">All<span class="c" id="cA"></span></button>
        <button data-filter="violation" aria-pressed="false">Below MAP<span class="c" id="cV"></span></button>
        <button data-filter="ok" aria-pressed="false">Compliant<span class="c" id="cO"></span></button>
        <button data-filter="error" aria-pressed="false">Check link<span class="c" id="cE"></span></button>
      </div>
      <select class="field" id="storeSel" aria-label="Retailer"><option value="">All retailers</option></select>
      <input class="field" id="q" type="search" placeholder="Search product, SKU or retailer" aria-label="Search">
      <span class="spacer"></span>
      <span class="shown" id="shown"></span>
      <button class="btn" id="csv" type="button">Export CSV</button>
    </div>
    <div class="table-wrap">
      <table>
        <thead><tr>
          <th data-k="store"><button type="button">Retailer</button></th>
          <th data-k="product"><button type="button">Product</button></th>
          <th data-k="sku"><button type="button">SKU</button></th>
          <th data-k="msrp" class="n"><button type="button">MSRP</button></th>
          <th data-k="map" class="n"><button type="button">MAP</button></th>
          <th data-k="advertised" class="n"><button type="button">Advertised</button></th>
          <th data-k="diff" class="n"><button type="button">vs MAP</button></th>
          <th data-k="pct" class="n"><button type="button">% vs MAP</button></th>
          <th data-k="status"><button type="button">Status</button></th>
        </tr></thead>
        <tbody id="rows"></tbody>
      </table>
      <div class="empty" id="empty" hidden>No listings match these filters.</div>
    </div>
  </section>

  <footer>
    <span>MAP = MSRP &times; 0.85, rounded to the cent. A listing is flagged when the advertised price is below MAP. Prices are read from public retailer pages; confirm before acting on a flag.</span>
    <span id="foot"></span>
  </footer>
</main>

<script type="application/json" id="audit-data">__AUDIT_DATA__</script>
<script>
(function () {
  "use strict";
  var D = JSON.parse(document.getElementById("audit-data").textContent);
  var rows = D.rows.map(function (r) {
    r.status = r.error ? "error" : (r.isViolation ? "violation" : "ok");
    return r;
  });
  var $ = function (id) { return document.getElementById(id); };
  var money = new Intl.NumberFormat("en-US", { style: "currency", currency: "USD" });
  var esc = function (s) { return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); };
  var safeUrl = function (u) { return /^https?:\/\//i.test(u || "") ? u : "#"; };
  var fmtDiff = function (d) { return d == null ? "" : (d < 0 ? "−" : "+") + money.format(Math.abs(d)); };
  var fmtPct = function (p) {
    if (p == null) return "";
    if (p !== 0 && Math.abs(p) < 0.05) return (p < 0 ? "−" : "+") + "<0.1%";
    return (p < 0 ? "−" : "+") + Math.abs(p).toFixed(1) + "%";
  };
  var plural = function (n, w) { return n + " " + w + (n === 1 ? "" : "s"); };

  $("mapPct").textContent = D.mapDiscountPct;

  // ---- Summary
  var priced = rows.filter(function (r) { return !r.error; });
  var nV = rows.filter(function (r) { return r.status === "violation"; }).length;
  var nO = rows.filter(function (r) { return r.status === "ok"; }).length;
  var nE = rows.filter(function (r) { return r.status === "error"; }).length;
  var stores = {};
  rows.forEach(function (r) {
    var s = stores[r.store] || (stores[r.store] = { name: r.store, v: 0, o: 0, e: 0 });
    s[r.status === "violation" ? "v" : r.status === "ok" ? "o" : "e"]++;
  });
  var storeList = Object.keys(stores).map(function (k) { return stores[k]; })
    .sort(function (a, b) { return b.v - a.v || (b.v + b.o) - (a.v + a.o) || a.name.localeCompare(b.name); });
  var storesInV = storeList.filter(function (s) { return s.v > 0; }).length;

  $("kV").textContent = nV;
  $("kVh").textContent = priced.length ? Math.round(nV / priced.length * 100) + "% of " + plural(priced.length, "priced listing") : "No priced listings";
  $("kO").textContent = nO;
  $("kOh").textContent = "At or above MAP";
  $("kE").textContent = nE;
  $("kR").innerHTML = storesInV + '<span style="font-size:16px;color:var(--muted);font-weight:500"> / ' + storeList.length + "</span>";
  $("kRh").textContent = "Retailers monitored: " + storeList.length;
  $("cA").textContent = rows.length; $("cV").textContent = nV; $("cO").textContent = nO; $("cE").textContent = nE;
  $("foot").textContent = plural(rows.length, "listing") + " · " + plural(storeList.length, "retailer");

  $("retailers").innerHTML = storeList.map(function (s) {
    var t = s.v + s.o + s.e || 1;
    var label = s.v + s.o === 0 ? '<span style="color:var(--amber);font-weight:600">Manual check</span>'
      : '<b class="' + (s.v ? "" : "zero") + '">' + s.v + "</b> of " + (s.v + s.o) + " below MAP";
    return '<button type="button" class="retailer" data-store="' + esc(s.name) + '">' +
      '<span class="name">' + esc(s.name) + '</span><span class="count num">' + label + "</span>" +
      '<span class="bar"><span class="v" style="width:' + (s.v / t * 100) + '%"></span><span class="o" style="width:' + (s.o / t * 100) + '%"></span><span class="e" style="width:' + (s.e / t * 100) + '%"></span></span></button>';
  }).join("");

  var sel = $("storeSel");
  storeList.slice().sort(function (a, b) { return a.name.localeCompare(b.name); }).forEach(function (s) {
    var o = document.createElement("option"); o.value = s.name; o.textContent = s.name; sel.appendChild(o);
  });

  // ---- State
  var state = { status: "all", store: "", q: "", key: null, dir: 1 };
  var statusRank = { violation: 0, ok: 1, error: 2 };

  function visible() {
    var q = state.q.trim().toLowerCase();
    var out = rows.filter(function (r) {
      if (state.status !== "all" && r.status !== state.status) return false;
      if (state.store && r.store !== state.store) return false;
      if (q && (r.store + " " + r.product + " " + r.sku + " " + r.note).toLowerCase().indexOf(q) === -1) return false;
      return true;
    });
    if (state.key) {
      var k = state.key, d = state.dir;
      out.sort(function (a, b) {
        var x = k === "status" ? statusRank[a.status] : a[k], y = k === "status" ? statusRank[b.status] : b[k];
        if (x == null && y == null) return 0;
        if (x == null) return 1;           // blanks always last
        if (y == null) return -1;
        return (typeof x === "number" ? x - y : String(x).localeCompare(String(y))) * d;
      });
    }
    return out;
  }

  function cell(v, cls) { return '<td class="' + cls + '">' + v + "</td>"; }

  function render() {
    var list = visible();
    $("rows").innerHTML = list.map(function (r) {
      if (r.error) {
        return '<tr class="is-e">' + cell(esc(r.store), "store") +
          '<td class="prod note-cell" colspan="7">' + esc(r.note) + ' &mdash; <a href="' + esc(safeUrl(r.url)) + '" target="_blank" rel="noopener">open page<span class="ext">↗</span></a></td>' +
          cell('<span class="pill e">Check link</span>', "") + "</tr>";
      }
      var v = r.isViolation;
      return '<tr class="' + (v ? "is-v" : "") + '">' +
        cell(esc(r.store), "store") +
        '<td class="prod"><a href="' + esc(safeUrl(r.url)) + '" target="_blank" rel="noopener">' + esc(r.product) + '<span class="ext">↗</span></a></td>' +
        cell('<span class="sku">' + esc(r.sku) + "</span>", "") +
        cell(money.format(r.msrp), "n dim") +
        cell(money.format(r.map), "n") +
        cell(money.format(r.advertised), "n adv") +
        cell('<span class="' + (v ? "neg" : "pos") + '">' + fmtDiff(r.diff) + "</span>", "n") +
        cell('<span class="' + (v ? "neg" : "pos") + '">' + fmtPct(r.pct) + "</span>", "n") +
        cell(v ? '<span class="pill v">Below MAP</span>' : '<span class="pill o">Compliant</span>', "") +
        "</tr>";
    }).join("");
    $("empty").hidden = list.length > 0;
    $("shown").textContent = list.length === rows.length ? "" : "Showing " + list.length + " of " + rows.length;

    document.querySelectorAll("#seg button").forEach(function (b) { b.setAttribute("aria-pressed", String(b.dataset.filter === state.status)); });
    document.querySelectorAll(".kpi[data-filter]").forEach(function (b) { b.setAttribute("aria-pressed", String(b.dataset.filter === state.status)); });
    document.querySelectorAll(".retailer").forEach(function (b) { b.classList.toggle("active", b.dataset.store === state.store); });
    document.querySelectorAll("th[data-k]").forEach(function (th) {
      if (th.dataset.k === state.key) th.setAttribute("aria-sort", state.dir === 1 ? "ascending" : "descending");
      else th.removeAttribute("aria-sort");
    });
    sel.value = state.store;
    return list;
  }

  // ---- Events
  document.querySelectorAll("[data-filter]").forEach(function (b) {
    b.addEventListener("click", function () {
      var f = b.dataset.filter;
      state.status = (b.classList.contains("kpi") && state.status === f) ? "all" : f;
      render();
    });
  });
  $("retailers").addEventListener("click", function (e) {
    var b = e.target.closest(".retailer"); if (!b) return;
    state.store = state.store === b.dataset.store ? "" : b.dataset.store;
    render();
  });
  sel.addEventListener("change", function () { state.store = sel.value; render(); });
  $("q").addEventListener("input", function (e) { state.q = e.target.value; render(); });
  document.querySelectorAll("th[data-k] button").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var k = btn.parentNode.dataset.k;
      if (state.key === k) state.dir = -state.dir; else { state.key = k; state.dir = 1; }
      render();
    });
  });
  $("csv").addEventListener("click", function () {
    var head = ["Retailer", "Product", "SKU", "MSRP", "MAP", "Advertised", "Diff vs MAP", "% vs MAP", "Status", "Note", "URL"];
    var q = function (v) { v = v == null ? "" : String(v); return /[",\n]/.test(v) ? '"' + v.replace(/"/g, '""') + '"' : v; };
    var lines = [head].concat(render().map(function (r) {
      return [r.store, r.product, r.sku, r.msrp, r.map, r.advertised, r.diff, r.pct,
        r.status === "violation" ? "Below MAP" : r.status === "ok" ? "Compliant" : "Check link", r.note, r.url];
    })).map(function (row) { return row.map(q).join(","); });
    var blob = new Blob([lines.join("\r\n")], { type: "text/csv" });
    var a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = "nasiol-map-report-" + D.generatedIso.slice(0, 10) + ".csv";
    document.body.appendChild(a); a.click(); a.remove();
  });

  render();
})();
</script>
</body>
</html>
"""


if __name__ == "__main__":
    main()
