import os
import re
from datetime import datetime
from zoneinfo import ZoneInfo
from urllib.parse import urljoin
import requests
from bs4 import BeautifulSoup

PRODUCTS = [
    {"name": "NL272", "sku": "NR001", "msrp": 385.00, "keywords": ["nl272", "nl 272"]},
    {"name": "ZR53", "sku": "NR002", "msrp": 126.00, "keywords": ["zr53", "zr 53"]},
    {"name": "XR03", "sku": "NR004", "msrp": 94.50, "keywords": ["xr03", "xr 03"]},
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
]

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
}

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

            # Direct product page check (e.g., Autoality .htm product URLs)
            url_prod = match_product(url.replace("-", " "))
            if url_prod and ("459p" in url or
