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
    {"name": "Grand Junction Detail Supply", "base": "https://imagefxgj.com", "urls": ["https://imagefxgj.com/p/nasiol/"]},
    {"name": "SNS Auto Supply", "base": "https://snsautosupply.com/", "urls": ["https://snsautosupply.com/collections/coatings?filter.p.vendor=Nasiol"]},
    {"name": "Shining Way", "base": "https://shiningwayonline.com/", "urls": ["https://shiningwayonline.com/collections/all"]},
    {"name": "The Refinery Detail Supply House", "base": "https://refineryds.com/", "urls": ["https://refineryds.com/collections/nasiol"]},
    {"name": "Super Detail", "base": "https://www.superdetail.com/", "urls": ["https://www.superdetail.com/collections/nasiol"]},
    {"name": "Peak Distributing", "base": "https://peakdistributingia.com/", "urls": ["https://peakdistributingia.com/search?q=nasiol"]},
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
        "urls": [
            "https://www.turcoautodetailing.com/online-store/Nasiol-CabinCare-500ml-Nano-Coating-For-Fabric-p819413011",
            "https://www.turcoautodetailing.com/online-store/Nasiol-XR03-Ceramic-Coating-Professional-Grade-Hydrophobic-Paint-Protection-p819413031",
            "https://www.turcoautodetailing.com/online-store/Nasiol-ZR53-Nano-Ceramic-Coating-50ml-p819413845",
            "https://www.turcoautodetailing.com/online-store/Nasiol-Rapid-Shine-Instant-Spray-Ceramic-Coating-&-Gloss-Booster-Quick-Shine-500ml-p819413820",
            "https://www.turcoautodetailing.com/online-store/Nasiol-NL272-Ultimate-Nano-Ceramic-Coating-50ml-p819413192",
            "https://www.turcoautodetailing.com/online-store/Nasiol-MetalCoat-F2-Nano-Ceramic-Coating-Spray-50ml-p819414309"
        ]
    },
    {
        "name": "BCI Supply",
        "base": "https://bcisupply.com",
        "urls": [
            "https://bcisupply.com/Nasiol-CabinCare-500mL_p_2096.html",
            "https://bcisupply.com/Nasiol-XR03-Nano-Ceramic-Coating-Kit-50mL_p_2092.html",
            "
