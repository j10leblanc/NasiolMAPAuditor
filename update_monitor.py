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
        "product": f"{prod['name']} ({prod['sku']})",
        "msrp": f"${prod['msrp']:.2f}",
        "map": f"${map_price:.2f}",
        "advertised": f"${price:.2f}",
        "diff": f"{'+' if diff >= 0 else '-'}${abs(diff):.2f}",
        "isViolation": is_violation,
        "error": False,
        "url": item_url
    })
    return is_violation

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
                all_results.append({
                    "store": store["name"], "product": "Store blocked automated check",
                    "msrp": "—", "map": "—", "advertised": "—", "diff": "—",
                    "isViolation": False, "error": True, "url": url
                })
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
            all_results.append({
                "store": store["name"], "product": "No pricing data parsed on page",
                "msrp": "—", "map": "—", "advertised": "—", "diff": "—",
                "isViolation": False, "error": True, "url": store["urls"][0]
            })

    # Sort violations to the top, followed by OK rows, and CHECK LINK rows at the bottom
    all_results.sort(key=lambda x: (not x["isViolation"], x["error"]))

    # Generate HTML Rows
    rows_html = ""
    for r in all_results:
        if r["error"]:
            badge = '<span class="badge warn">CHECK LINK</span>'
            row_cls = ' class="warn-row"'
            adv = r["advertised"]
        else:
            badge = '<span class="badge violation">BELOW MAP</span>' if r["isViolation"] else '<span class="badge ok">OK</span>'
            row_cls = ' class="violation"' if r["isViolation"] else ""
            adv = f"<strong>{r['advertised']}</strong>"

        rows_html += f"""
        <tr{row_cls}>
          <td>{r['store']}</td>
          <td><a class="link" href="{r['url']}" target="_blank">{r['product']}</a></td>
          <td>{r['msrp']}</td>
          <td>{r['map']}</td>
          <td>{adv}</td>
          <td>{r['diff']}</td>
          <td>{badge}</td>
        </tr>"""

    timestamp = datetime.now(ZoneInfo("America/Chicago")).strftime("%B %d, %Y at %I:%M %p %Z")
    status_msg = f"Last updated {timestamp} — {violation_count} below-MAP listing(s) found across {success_count} checked entries."

    html_out = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Nasiol MAP Monitor</title>
  <style>
    :root {{ --bg: #0f1c18; --card: #162822; --border: #243e35; --text: #f3f7f5; --muted: #9eb5ac; --danger: #e05252; --danger-bg: rgba(224, 82, 82, 0.16); --ok: #4ade80; --ok-bg: rgba(74, 222, 128, 0.13); --accent: #5eead4; }}
    body {{ font-family: -apple-system, sans-serif; background: var(--bg); color: var(--text); padding: 24px; line-height: 1.5; margin: 0; }}
    .container {{ max-width: 1100px; margin: 0 auto; }}
    header {{ display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 12px; border-bottom: 1px solid var(--border); padding-bottom: 16px; margin-bottom: 20px; }}
    h1 {{ margin: 0; font-size: 1.4rem; }}
    .sub {{ color: var(--muted); font-size: 0.9rem; margin-top: 4px; }}
    .status-bar {{ background: var(--card); border: 1px solid var(--border); padding: 12px 16px; border-radius: 8px; margin-bottom: 20px; font-size: 0.92rem; }}
    table {{ width: 100%; border-collapse: collapse; background: var(--card); border-radius: 8px; overflow: hidden; border: 1px solid var(--border); }}
    th, td {{ padding: 12px 14px; text-align: left; border-bottom: 1px solid var(--border); font-size: 0.92rem; }}
    th {{ background: #12221c; color: var(--muted); cursor: pointer; user-select: none; position: relative; }}
    th:hover {{ background: #1a3028; color: var(--text); }}
    th::after {{ content: ' \u2195'; opacity: 0.3; font-size: 0.8em; }}
    th.asc::after {{ content: ' \u2191'; opacity: 1; }}
    th.desc::after {{ content: ' \u2193'; opacity: 1; }}
    tr.violation {{ background: var(--danger-bg); }}
    tr.warn-row td {{ color: var(--muted); }}
    .badge {{ padding: 3px 8px; border-radius: 4px; font-size: 0.78rem; font-weight: 700; }}
    .badge.violation {{ background: var(--danger); color: #fff; }}
    .badge.ok {{ background: var(--ok-bg); color: var(--ok); }}
    .badge.warn {{ background: #243e35; color: #cfe0d9; }}
    a.link {{ color: var(--accent); text-decoration: none; }}
  </style>
</head>
<body>
  <div class="container">
    <header>
      <div>
        <h1>Nasiol MAP Auditor v1.0</h1>
        <div class="sub">Checks advertised prices against MAP (15% off MSRP)</div>
      </div>
      <div class="sub">Prices last updated: <strong>{timestamp}</strong></div>
    </header>
    <div class="status-bar">{status_msg}</div>
    <table>
      <thead><tr>
        <th>Store</th><th>Product (SKU)</th><th>MSRP</th><th>MAP Floor</th><th>Advertised</th><th>Diff vs MAP</th><th>Status</th>
      </tr></thead>
      <tbody>{rows_html}</tbody>
    </table>
  </div>
  <script>
    document.addEventListener('DOMContentLoaded', () => {{
      const getCellValue = (tr, idx) => tr.children[idx].innerText || tr.children[idx].textContent;
      const comparer = (idx, asc) => (a, b) => ((v1, v2) => {{
        // Strip out $ + - and commas to allow proper math sorting
        const num1 = parseFloat(v1.replace(/[^0-9.-]+/g, ''));
        const num2 = parseFloat(v2.replace(/[^0-9.-]+/g, ''));
        if (v1 !== '' && v2 !== '' && !isNaN(num1) && !isNaN(num2) && v1.includes('$')) {{
          return num1 - num2;
        }}
        return v1.toString().localeCompare(v2);
      }})(getCellValue(asc ? a : b, idx), getCellValue(asc ? b : a, idx));

      document.querySelectorAll('th').forEach(th => th.addEventListener('click', (() => {{
        const table = th.closest('table');
        const tbody = table.querySelector('tbody');
        const asc = !th.classList.contains('asc');
        
        // Reset classes
        table.querySelectorAll('th').forEach(h => h.classList.remove('asc', 'desc'));
        th.classList.add(asc ? 'asc' : 'desc');
        
        Array.from(tbody.querySelectorAll('tr'))
          .sort(comparer(Array.from(th.parentNode.children).indexOf(th), asc))
          .forEach(tr => tbody.appendChild(tr));
      }})));
    }});
  </script>
</body>
</html>"""

    with open("index.html", "w", encoding="utf-8") as f:
        f.write(html_out)

if __name__ == "__main__":
    main()
