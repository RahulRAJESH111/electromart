"""
ElectroMart - Seed Data Script
Run this script to populate the database with sample products
"""

import os
import sys
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import products_col, users_col, bcrypt

# Sample Products Data
SAMPLE_PRODUCTS = [
    # Mobiles
    {
        "name": "iPhone 15 Pro Max",
        "category": "mobiles",
        "brand": "Apple",
        "price": 159900,
        "discount": 10,
        "description": "The most powerful iPhone ever with A17 Pro chip, titanium design, and advanced camera system. Features a 6.7-inch Super Retina XDR display with ProMotion technology.",
        "specifications": "<ul><li><strong>Display:</strong> 6.7-inch Super Retina XDR OLED</li><li><strong>Processor:</strong> A17 Pro chip</li><li><strong>RAM:</strong> 8GB</li><li><strong>Storage:</strong> 256GB / 512GB / 1TB</li><li><strong>Camera:</strong> 48MP Main, 12MP Ultra Wide, 12MP Telephoto</li><li><strong>Battery:</strong> 4422 mAh</li><li><strong>OS:</strong> iOS 17</li></ul>",
        "stock": 50,
        "image": "",
    },
    {
        "name": "Samsung Galaxy S24 Ultra",
        "category": "mobiles",
        "brand": "Samsung",
        "price": 129999,
        "discount": 15,
        "description": "The ultimate Galaxy experience with built-in S Pen, 200MP camera, and Galaxy AI features. Features a 6.8-inch QHD+ Dynamic AMOLED display.",
        "specifications": "<ul><li><strong>Display:</strong> 6.8-inch QHD+ Dynamic AMOLED</li><li><strong>Processor:</strong> Snapdragon 8 Gen 3</li><li><strong>RAM:</strong> 12GB</li><li><strong>Storage:</strong> 256GB / 512GB / 1TB</li><li><strong>Camera:</strong> 200MP Main, 50MP + 12MP Telephoto, 12MP Ultra Wide</li><li><strong>Battery:</strong> 5000 mAh</li><li><strong>OS:</strong> Android 14</li></ul>",
        "stock": 45,
        "image": "",
    },
    {
        "name": "OnePlus 12",
        "category": "mobiles",
        "brand": "OnePlus",
        "price": 69999,
        "discount": 12,
        "description": "Flagship killer with Hasselblad cameras, 100W charging, and Snapdragon 8 Gen 3. The 6.82-inch ProXDR display delivers stunning visuals.",
        "specifications": "<ul><li><strong>Display:</strong> 6.82-inch 2K ProXDR</li><li><strong>Processor:</strong> Snapdragon 8 Gen 3</li><li><strong>RAM:</strong> 12GB / 16GB</li><li><strong>Storage:</strong> 256GB / 512GB</li><li><strong>Camera:</strong> 50MP + 64MP + 48MP Hasselblad</li><li><strong>Battery:</strong> 5400 mAh</li><li><strong>Charging:</strong> 100W SuperVOOC</li></ul>",
        "stock": 40,
        "image": "",
    },
    {
        "name": "Xiaomi 14 Ultra",
        "category": "mobiles",
        "brand": "Xiaomi",
        "price": 99999,
        "discount": 8,
        "description": "Professional photography flagship with Leica Summilux lenses and 1-inch sensor. Ultimate creative companion for mobile photographers.",
        "specifications": "<ul><li><strong>Display:</strong> 6.73-inch 2K AMOLED</li><li><strong>Processor:</strong> Snapdragon 8 Gen 3</li><li><strong>RAM:</strong> 16GB</li><li><strong>Storage:</strong> 512GB</li><li><strong>Camera:</strong> 50MP Quad Leica</li><li><strong>Battery:</strong> 5000 mAh</li><li><strong>Charging:</strong> 90W HyperCharge</li></ul>",
        "stock": 25,
        "image": "",
    },
    
    # Laptops
    {
        "name": "MacBook Pro 16-inch M3 Max",
        "category": "laptops",
        "brand": "Apple",
        "price": 249900,
        "discount": 5,
        "description": "The most powerful MacBook Pro ever with M3 Max chip. Incredible performance for professionals with up to 128GB unified memory.",
        "specifications": "<ul><li><strong>Display:</strong> 16.2-inch Liquid Retina XDR</li><li><strong>Processor:</strong> Apple M3 Max</li><li><strong>RAM:</strong> 36GB / 48GB / 64GB / 96GB / 128GB</li><li><strong>Storage:</strong> 512GB / 1TB / 2TB / 4TB SSD</li><li><strong>Graphics:</strong> 30-core / 40-core GPU</li><li><strong>Battery:</strong> 100Wh</li><li><strong>OS:</strong> macOS Sonoma</li></ul>",
        "stock": 20,
        "image": "",
    },
    {
        "name": "Dell XPS 15 OLED",
        "category": "laptops",
        "brand": "Dell",
        "price": 189990,
        "discount": 18,
        "description": "Premium Windows laptop with stunning 3.5K OLED display, 13th Gen Intel processors, and sleek infinityEdge design.",
        "specifications": "<ul><li><strong>Display:</strong> 15.6-inch 3.5K OLED Touch</li><li><strong>Processor:</strong> Intel Core i9-13900H</li><li><strong>RAM:</strong> 32GB DDR5</li><li><strong>Storage:</strong> 1TB NVMe SSD</li><li><strong>Graphics:</strong> NVIDIA RTX 4060 8GB</li><li><strong>Battery:</strong> 85Wh</li><li><strong>OS:</strong> Windows 11</li></ul>",
        "stock": 15,
        "image": "",
    },
    {
        "name": "ASUS ROG Strix G16",
        "category": "laptops",
        "brand": "ASUS",
        "price": 149990,
        "discount": 20,
        "description": "Ultimate gaming laptop with RTX 4070, 165Hz display, and powerful cooling. Dominate any game with superior performance.",
        "specifications": "<ul><li><strong>Display:</strong> 16-inch FHD+ 165Hz</li><li><strong>Processor:</strong> Intel Core i9-13980HX</li><li><strong>RAM:</strong> 16GB DDR5</li><li><strong>Storage:</strong> 1TB NVMe SSD</li><li><strong>Graphics:</strong> NVIDIA RTX 4070 8GB</li><li><strong>Battery:</strong> 90Wh</li><li><strong>OS:</strong> Windows 11</li></ul>",
        "stock": 18,
        "image": "",
    },
    {
        "name": "HP Spectre x360 14",
        "category": "laptops",
        "brand": "HP",
        "price": 129990,
        "discount": 15,
        "description": "Premium 2-in-1 convertible with stunning design, OLED display, and Intel Evo platform. Perfect for professionals on the go.",
        "specifications": "<ul><li><strong>Display:</strong> 13.5-inch 3K OLED Touch</li><li><strong>Processor:</strong> Intel Core i7-1355U</li><li><strong>RAM:</strong> 16GB LPDDR4x</li><li><strong>Storage:</strong> 1TB NVMe SSD</li><li><strong>Graphics:</strong> Intel Iris Xe</li><li><strong>Battery:</strong> 66Wh</li><li><strong>OS:</strong> Windows 11</li></ul>",
        "stock": 22,
        "image": "",
    },
    
    # Headphones
    {
        "name": "Sony WH-1000XM5",
        "category": "headphones",
        "brand": "Sony",
        "price": 34990,
        "discount": 25,
        "description": "Industry-leading noise cancellation with exceptional sound quality. 30-hour battery life and crystal-clear voice pickup.",
        "specifications": "<ul><li><strong>Type:</strong> Over-ear Wireless</li><li><strong>Driver:</strong> 30mm</li><li><strong>Noise Cancellation:</strong> Yes, Auto NC Optimizer</li><li><strong>Battery:</strong> 30 hours</li><li><strong>Charging:</strong> USB-C, 3-hour charge</li><li><strong>Codecs:</strong> LDAC, DSEE Extreme</li><li><strong>Weight:</strong> 250g</li></ul>",
        "stock": 60,
        "image": "",
    },
    {
        "name": "Apple AirPods Pro 2nd Gen",
        "category": "headphones",
        "brand": "Apple",
        "price": 24900,
        "discount": 15,
        "description": "Active Noise Cancellation, Adaptive Audio, and personalized Spatial Audio. The ultimate AirPods experience.",
        "specifications": "<ul><li><strong>Type:</strong> In-ear True Wireless</li><li><strong>Driver:</strong> Custom Apple</li><li><strong>Noise Cancellation:</strong> Yes, Adaptive</li><li><strong>Battery:</strong> 6h + 30h with case</li><li><strong>Charging:</strong> MagSafe / USB-C</li><li><strong>Chip:</strong> Apple H2</li><li><strong>Water Resistance:</strong> IPX4</li></ul>",
        "stock": 80,
        "image": "",
    },
    {
        "name": "Bose QuietComfort Ultra",
        "category": "headphones",
        "brand": "Bose",
        "price": 32900,
        "discount": 10,
        "description": "World-class noise cancellation and immersive audio. CustomTune technology personalizes sound to your ears.",
        "specifications": "<ul><li><strong>Type:</strong> Over-ear Wireless</li><li><strong>Driver:</strong> 35mm</li><li><strong>Noise Cancellation:</strong> Yes, CustomTune</li><li><strong>Battery:</strong> 24 hours</li><li><strong>Charging:</strong> USB-C, 3-hour charge</li><li><strong>Spatial Audio:</strong> Yes</li><li><strong>Weight:</strong> 250g</li></ul>",
        "stock": 45,
        "image": "",
    },
    {
        "name": "JBL Tune 770NC",
        "category": "headphones",
        "brand": "JBL",
        "price": 5999,
        "discount": 30,
        "description": "Wireless headphones with Adaptive Noise Cancelling and JBL Pure Bass Sound. Great value for everyday listening.",
        "specifications": "<ul><li><strong>Type:</strong> Over-ear Wireless</li><li><strong>Driver:</strong> 40mm</li><li><strong>Noise Cancellation:</strong> Adaptive ANC</li><li><strong>Battery:</strong> 70 hours (44h with ANC)</li><li><strong>Charging:</strong> USB-C, 2-hour charge</li><li><strong>JBL App:</strong> Yes</li><li><strong>Weight:</strong> 232g</li></ul>",
        "stock": 100,
        "image": "",
    },
    
    # TVs
    {
        "name": "Samsung OLED 77-inch S90C",
        "category": "tvs",
        "brand": "Samsung",
        "price": 349990,
        "discount": 22,
        "description": "Self-lit OLED pixels for perfect blacks and infinite contrast. Neural Quantum Processor upscales content to 4K.",
        "specifications": "<ul><li><strong>Display:</strong> 77-inch OLED 4K</li><li><strong>Resolution:</strong> 3840 x 2160</li><li><strong>Refresh Rate:</strong> 144Hz</li><li><strong>Smart TV:</strong> Tizen</li><li><strong>HDR:</strong> HDR10+, HLG</li><li><strong>Gaming:</strong> Game Motion Plus, VRR</li><li><strong>Audio:</strong> 40W Dolby Atmos</li></ul>",
        "stock": 10,
        "image": "",
    },
    {
        "name": "LG C3 65-inch OLED",
        "category": "tvs",
        "brand": "LG",
        "price": 209990,
        "discount": 18,
        "description": "Self-lit OLED evo technology with webOS 23. α9 AI Processor 4K for stunning picture quality.",
        "specifications": "<ul><li><strong>Display:</strong> 65-inch OLED evo 4K</li><li><strong>Resolution:</strong> 3840 x 2160</li><li><strong>Refresh Rate:</strong> 120Hz</li><li><strong>Smart TV:</strong> webOS 23</li><li><strong>HDR:</strong> Dolby Vision, HDR10, HLG</li><li><strong>Gaming:</strong> VRR, G-Sync, FreeSync</li><li><strong>Audio:</strong> 40W Dolby Atmos</li></ul>",
        "stock": 15,
        "image": "",
    },
    {
        "name": "Sony Bravia XR A80L 55-inch",
        "category": "tvs",
        "brand": "Sony",
        "price": 159990,
        "discount": 12,
        "description": "Cognitive Processor XR delivers incredibly realistic pictures. Google TV with hands-free voice control.",
        "specifications": "<ul><li><strong>Display:</strong> 55-inch OLED 4K</li><li><strong>Resolution:</strong> 3840 x 2160</li><li><strong>Refresh Rate:</strong> 120Hz</li><li><strong>Smart TV:</strong> Google TV</li><li><strong>HDR:</strong> Dolby Vision, HDR10, HLG</li><li><strong>Processor:</strong> Cognitive Processor XR</li><li><strong>Audio:</strong> 50W Acoustic Surface Audio+</li></ul>",
        "stock": 12,
        "image": "",
    },
    
    # Cameras
    {
        "name": "Sony Alpha A7 IV",
        "category": "cameras",
        "brand": "Sony",
        "price": 239998,
        "discount": 8,
        "description": "Full-frame mirrorless camera with 33MP sensor, 4K 60p video, and Real-time Eye AF. Perfect hybrid shooter.",
        "specifications": "<ul><li><strong>Sensor:</strong> 33MP Full-frame CMOS</li><li><strong>ISO:</strong> 100-51200</li><li><strong>Video:</strong> 4K 60p, 10-bit</li><li><strong>AF Points:</strong> 759-point phase-detect</li><li><strong>Stabilization:</strong> 5-axis IBIS</li><li><strong>Screen:</strong> 3-inch vari-angle touch</li><li><strong>Weather Sealed:</strong> Yes</li></ul>",
        "stock": 18,
        "image": "",
    },
    {
        "name": "Canon EOS R6 Mark II",
        "category": "cameras",
        "brand": "Canon",
        "price": 249995,
        "discount": 10,
        "description": "Professional mirrorless with 24.2MP Full-frame sensor, 40fps burst, and advanced subject detection.",
        "specifications": "<ul><li><strong>Sensor:</strong> 24.2MP Full-frame CMOS</li><li><strong>ISO:</strong> 100-102400</li><li><strong>Video:</strong> 4K 60p, 6K RAW</li><li><strong>AF Points:</strong> Dual Pixel CMOS AF II</li><li><strong>Stabilization:</strong> 8-stop IBIS</li><li><strong>Screen:</strong> 3-inch vari-angle</li><li><strong>Weather Sealed:</strong> Yes</li></ul>",
        "stock": 15,
        "image": "",
    },
    {
        "name": "GoPro Hero 12 Black",
        "category": "cameras",
        "brand": "GoPro",
        "price": 32988,
        "discount": 15,
        "description": "Ultimate action camera with 5.3K video, HyperSmooth 6.0 stabilization, and improved battery life.",
        "specifications": "<ul><li><strong>Sensor:</strong> 1/1.9-inch CMOS</li><li><strong>Video:</strong> 5.3K60, 4K120</li><li><strong>Photo:</strong> 27MP</li><li><strong>Stabilization:</strong> HyperSmooth 6.0</li><li><strong>Waterproof:</strong> 10m</li><li><strong>Battery:</strong> 1720mAh Enduro</li><li><strong>Connectivity:</strong> Wi-Fi, Bluetooth</li></ul>",
        "stock": 40,
        "image": "",
    },
    
    # Accessories
    {
        "name": "Apple Watch Ultra 2",
        "category": "accessories",
        "brand": "Apple",
        "price": 89900,
        "discount": 8,
        "description": "The most rugged and capable Apple Watch. Built for endurance, exploration, and adventure.",
        "specifications": "<ul><li><strong>Display:</strong> 49mm Always-On Retina</li><li><strong>Case:</strong> Titanium</li><li><strong>Battery:</strong> 36 hours (72h Low Power)</li><li><strong>Water:</strong> 100m depth rating</li><li><strong>GPS:</strong> Dual-frequency precision</li><li><strong>Sensors:</strong> ECG, SpO2, Temp</li><li><strong>OS:</strong> watchOS 10</li></ul>",
        "stock": 35,
        "image": "",
    },
    {
        "name": "Samsung Galaxy Watch 6 Classic",
        "category": "accessories",
        "brand": "Samsung",
        "price": 39999,
        "discount": 20,
        "description": "Premium smartwatch with rotating bezel, Sapphire Crystal display, and comprehensive health tracking.",
        "specifications": "<ul><li><strong>Display:</strong> 44mm Super AMOLED</li><li><strong>Case:</strong> Stainless Steel</li><li><strong>Battery:</strong> 40 hours</li><li><strong>Water:</strong> 50m (5ATM)</li><li><strong>GPS:</strong> Dual-frequency</li><li><strong>Sensors:</strong> ECG, BP, SpO2</li><li><strong>OS:</strong> Wear OS 4</li></ul>",
        "stock": 50,
        "image": "",
    },
    {
        "name": "Anker 737 Power Bank 24000mAh",
        "category": "accessories",
        "brand": "Anker",
        "price": 4999,
        "discount": 25,
        "description": "High-capacity power bank with 140W output, perfect for charging laptops and multiple devices on the go.",
        "specifications": "<ul><li><strong>Capacity:</strong> 24000mAh</li><li><strong>Output:</strong> 140W total</li><li><strong>Ports:</strong> 2 USB-C, 1 USB-A</li><li><strong>Input:</strong> 65W USB-C</li><li><strong>Display:</strong> Smart LED</li><li><strong>Weight:</strong> 628g</li><li><strong>Certification:</strong> FAA compliant</li></ul>",
        "stock": 120,
        "image": "",
    },
    {
        "name": "Logitech MX Master 3S",
        "category": "accessories",
        "brand": "Logitech",
        "price": 8999,
        "discount": 15,
        "description": "Advanced wireless mouse with 8K DPI sensor, quiet clicks, and multi-device connectivity.",
        "specifications": "<ul><li><strong>Sensor:</strong> 8000 DPI Darkfield</li><li><strong>Battery:</strong> 70 days</li><li><strong>Buttons:</strong> 7 customizable</li><li><strong>Connectivity:</strong> Bluetooth, USB Receiver</li><li><strong>Scroll:</strong> MagSpeed electromagnetic</li><li><strong>Weight:</strong> 141g</li><li><strong>Compatibility:</strong> Windows, macOS</li></ul>",
        "stock": 75,
        "image": "",
    },
]


def seed_database():
    """Seed the database with sample products"""
    print("Starting database seeding...")
    
    # Check if products already exist
    existing_count = products_col.count_documents({})
    if existing_count > 0:
        print(f"Database already has {existing_count} products.")
        response = input("Do you want to add more products? (y/n): ")
        if response.lower() != 'y':
            print("Seeding cancelled.")
            return
    
    # Add products
    products = []
    for product in SAMPLE_PRODUCTS:
        product['avg_rating'] = 0
        product['review_count'] = 0
        product['created_at'] = datetime.utcnow()
        products.append(product)
    
    if products:
        result = products_col.insert_many(products)
        print(f"✓ Successfully added {len(result.inserted_ids)} products to the database!")
        
        # Print summary
        categories = {}
        for p in SAMPLE_PRODUCTS:
            cat = p['category']
            categories[cat] = categories.get(cat, 0) + 1
        
        print("\n📦 Products added by category:")
        for cat, count in categories.items():
            print(f"   - {cat.capitalize()}: {count}")
    else:
        print("No products to add.")
    
    print("\n✅ Database seeding complete!")
    print("\n🚀 You can now run the application with:")
    print("   python app.py")


if __name__ == "__main__":
    seed_database()
