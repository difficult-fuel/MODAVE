import json
import os
import sqlite3
from flask import current_app, g
from werkzeug.security import generate_password_hash


def get_db() -> sqlite3.Connection:
    """Return a request-scoped SQLite connection with foreign keys enabled."""
    if "db" not in g:
        db_path = current_app.config["DATABASE_PATH"]
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        conn = sqlite3.connect(db_path, detect_types=sqlite3.PARSE_DECLTYPES)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        g.db = conn
    return g.db


def close_db(_error=None) -> None:
    """Close the request-scoped SQLite connection if open."""
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db() -> None:
    """Initialize database tables from schema.sql and ensure backward-compatible columns."""
    db = get_db()
    schema_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "schema.sql")
    with open(schema_path, "r", encoding="utf-8") as f:
        db.executescript(f.read())

    cols = {row["name"] for row in db.execute("PRAGMA table_info(products)").fetchall()}
    if "gallery_images" not in cols:
        db.execute("ALTER TABLE products ADD COLUMN gallery_images TEXT NOT NULL DEFAULT '[]'")
    db.commit()


def _unsplash(photo_id: str) -> str:
    return f"https://images.unsplash.com/{photo_id}?auto=format&fit=crop&w=900&q=80"


SEED_PRODUCTS = [
    # ==================== MEN (6) ====================
    {
        "slug": "linen-resort-shirt",
        "sku": "MDV-M-101",
        "name": "Linen Resort Shirt",
        "category": "Men",
        "price": 1799,
        "original_price": 2299,
        "short_description": "Breathable European flax shirt tailored for effortless warm-weather dressing.",
        "description": (
            "Crafted from 100% breathable European flax linen with a relaxed camp collar, "
            "mother-of-pearl buttons, and clean french-seamed interior finishing. "
            "Pre-washed for immediate softness and natural drape."
        ),
        "fabric_care": "100% European Linen · Machine wash cold gentle · Line dry in shade",
        "fit_notes": "Relaxed tailored fit. Model is 6'1\" wearing size M.",
        "image_url": "/static/images/linen-resort-shirt.webp",
        "gallery_images": [
            "/static/images/linen-resort-shirt.webp",
            _unsplash("photo-1596755094514-f87e34085b2c"),
            _unsplash("photo-1602810318383-e386cc2a3ccf"),
        ],
        "badge": "BESTSELLER",
        "sizes": ["S", "M", "L", "XL"],
        "colors": [
            ("Ivory", "#f3efe6", 10),
            ("Charcoal", "#242426", 8),
            ("Sand", "#cbb694", 4),
        ],
    },
    {
        "slug": "classic-crew-tee",
        "sku": "MDV-M-102",
        "name": "Classic Crew Tee",
        "category": "Men",
        "price": 899,
        "original_price": 1199,
        "short_description": "Heavyweight 240 GSM combed cotton jersey with structured rib collar.",
        "description": (
            "An everyday foundation engineered from 240 GSM organic combed cotton. "
            "Features a high-recovery rib-knit crew neckline, reinforced shoulder seams, "
            "and a clean silhouette built to hold its shape wash after wash."
        ),
        "fabric_care": "100% Combed Cotton (240 GSM) · Machine wash cold · Do not tumble dry",
        "fit_notes": "Regular modern fit. True to size.",
        "image_url": "/static/images/classic-crew-tee.webp",
        "gallery_images": [
            "/static/images/classic-crew-tee.webp",
            _unsplash("photo-1583743814966-8936f5b7be1a"),
        ],
        "badge": "ESSENTIAL",
        "sizes": ["S", "M", "L", "XL"],
        "colors": [
            ("Obsidian", "#151517", 14),
            ("Bone", "#ebe6dc", 12),
            ("Espresso", "#4a372c", 6),
        ],
    },
    {
        "slug": "limited-bomber-jacket",
        "sku": "MDV-M-103",
        "name": "Limited Bomber Jacket",
        "category": "Men",
        "price": 4499,
        "original_price": 5499,
        "short_description": "Structured matte twill outer layer with satin lining and brushed gunmetal hardware.",
        "description": (
            "A limited-edition architectural bomber cut from water-repellent Japanese cotton-nylon twill. "
            "Finished with a two-way brushed gunmetal zip, quilted interior pocket, and tonal ribbed cuffs."
        ),
        "fabric_care": "62% Cotton, 38% Recycled Nylon · Dry clean recommended",
        "fit_notes": "Slightly boxy cropped fit designed for layering.",
        "image_url": "/static/images/limited-bomber-jacket.webp",
        "gallery_images": [
            "/static/images/limited-bomber-jacket.webp",
            _unsplash("photo-1551028719-00167b16eac5"),
            _unsplash("photo-1591047139829-d91aecb6caea"),
        ],
        "badge": "LIMITED",
        "sizes": ["S", "M", "L", "XL"],
        "colors": [
            ("Jet Black", "#141414", 5),
            ("Olive", "#49503d", 3),
        ],
    },
    {
        "slug": "slim-fit-chinos",
        "sku": "MDV-M-104",
        "name": "Slim Fit Chinos",
        "category": "Men",
        "price": 2199,
        "original_price": 2699,
        "short_description": "Stretch cotton twill trousers balancing tailored lines with all-day ease.",
        "description": (
            "Cut in a clean tapered silhouette from peached 98% cotton twill with 2% elastane. "
            "Detailed with corozo nut buttons, deep slant pockets, and a concealed coin pocket."
        ),
        "fabric_care": "98% Cotton, 2% Elastane · Machine wash cold inside out",
        "fit_notes": "Slim tapered leg with mid-rise waist.",
        "image_url": "/static/images/slim-fit-chinos.webp",
        "gallery_images": [
            "/static/images/slim-fit-chinos.webp",
            _unsplash("photo-1617137968427-85924c800a22"),
        ],
        "badge": "",
        "sizes": ["S", "M", "L", "XL"],
        "colors": [
            ("Stone", "#c9beab", 9),
            ("Midnight", "#1c2230", 7),
            ("Black", "#121212", 11),
        ],
    },
    {
        "slug": "merino-knit-crewneck",
        "sku": "MDV-M-105",
        "name": "Merino Knit Crewneck",
        "category": "Men",
        "price": 2799,
        "original_price": 3399,
        "short_description": "Fine-gauge extra-fine merino wool pullover with ribbed cuffs and seamless drape.",
        "description": (
            "Knitted from 100% Australian extra-fine merino yarn for natural thermoregulation "
            "and featherlight warmth. Ideal layered over crisp shirting or worn solo."
        ),
        "fabric_care": "100% Extra-Fine Merino Wool · Hand wash cold flat dry",
        "fit_notes": "Classic regular fit.",
        "image_url": _unsplash("photo-1576566588028-4147f3842f27"),
        "gallery_images": [
            _unsplash("photo-1576566588028-4147f3842f27"),
            _unsplash("photo-1516826957135-700dedea698c"),
        ],
        "badge": "NEW",
        "sizes": ["S", "M", "L", "XL"],
        "colors": [
            ("Oatmeal", "#ddd5c7", 8),
            ("Charcoal", "#2b2b2e", 6),
        ],
    },
    {
        "slug": "structured-wool-overcoat",
        "sku": "MDV-M-106",
        "name": "Structured Wool Overcoat",
        "category": "Men",
        "price": 5999,
        "original_price": 7499,
        "short_description": "Full-length double-faced wool-blend coat with clean notched lapels.",
        "description": (
            "An architectural outer layer tailored in brushed Italian wool-blend melton. "
            "Designed with concealed horn buttons, interior welt pockets, and smooth satin lining."
        ),
        "fabric_care": "75% Virgin Wool, 25% Polyamide · Dry clean only",
        "fit_notes": "Tailored over-suit cut. True to size.",
        "image_url": _unsplash("photo-1507679799987-c73779587ccf"),
        "gallery_images": [
            _unsplash("photo-1507679799987-c73779587ccf"),
            _unsplash("photo-1591047139829-d91aecb6caea"),
        ],
        "badge": "LIMITED",
        "sizes": ["S", "M", "L", "XL"],
        "colors": [
            ("Espresso", "#33261f", 4),
            ("Noir", "#141416", 6),
        ],
    },
    # ==================== WOMEN (6) ====================
    {
        "slug": "tailored-wool-blend-blazer",
        "sku": "MDV-W-201",
        "name": "Tailored Wool-Blend Blazer",
        "category": "Women",
        "price": 3499,
        "original_price": 4299,
        "short_description": "Single-breasted architectural blazer with crisp lapels and breathable cupro lining.",
        "description": (
            "Precision-tailored for desk-to-evening versatility. Features lightly padded shoulders, "
            "welt pockets, and a fluid drape in crease-resistant suiting fabric."
        ),
        "fabric_care": "55% Wool, 42% Recycled Polyester, 3% Elastane · Dry clean only",
        "fit_notes": "Relaxed structured tailoring. Size down for a closer fit.",
        "image_url": _unsplash("photo-1539109136881-3be0616acf4b"),
        "gallery_images": [
            _unsplash("photo-1539109136881-3be0616acf4b"),
            _unsplash("photo-1485968579580-b6d095142e6e"),
        ],
        "badge": "NEW",
        "sizes": ["XS", "S", "M", "L"],
        "colors": [
            ("Noir", "#141414", 8),
            ("Camel", "#b69168", 5),
            ("Oat", "#dfd6c7", 4),
        ],
    },
    {
        "slug": "silk-drape-summer-dress",
        "sku": "MDV-W-202",
        "name": "Silk-Drape Summer Dress",
        "category": "Women",
        "price": 2499,
        "original_price": 2999,
        "short_description": "Bias-cut midi silhouette in fluid viscose-silk blend with subtle sheen.",
        "description": (
            "Designed to skim the silhouette effortlessly, this bias-cut midi dress features "
            "adjustable fine straps, French seams, and an understated liquid drape."
        ),
        "fabric_care": "75% EcoVero Viscose, 25% Mulberry Silk · Hand wash cold",
        "fit_notes": "Bias-cut fluid drape. True to size.",
        "image_url": _unsplash("photo-1595777457583-95e059d581b8"),
        "gallery_images": [
            _unsplash("photo-1595777457583-95e059d581b8"),
            _unsplash("photo-1515886657613-9f3515b0c78f"),
        ],
        "badge": "BESTSELLER",
        "sizes": ["XS", "S", "M", "L"],
        "colors": [
            ("Champagne", "#dec8a6", 7),
            ("Obsidian", "#151517", 10),
        ],
    },
    {
        "slug": "pleated-atelier-trousers",
        "sku": "MDV-W-203",
        "name": "Pleated Atelier Trousers",
        "category": "Women",
        "price": 2699,
        "original_price": None,
        "short_description": "High-waisted double-pleat wide-leg trousers with elongated drape.",
        "description": (
            "Tailored with twin front pleats and an elongated wide leg that creates sharp movement. "
            "Finished with a concealed hook-and-bar closure and side-seam pockets."
        ),
        "fabric_care": "70% Tencel Lyocell, 30% Linen · Gentle cold wash",
        "fit_notes": "High-rise wide leg. Inseam 31 inches.",
        "image_url": _unsplash("photo-1509631179647-0177331693ae"),
        "gallery_images": [
            _unsplash("photo-1509631179647-0177331693ae"),
            _unsplash("photo-1594633312681-425c7b97ccd1"),
        ],
        "badge": "NEW",
        "sizes": ["XS", "S", "M", "L"],
        "colors": [
            ("Warm Ivory", "#ede7dc", 6),
            ("Charcoal", "#2c2c30", 9),
        ],
    },
    {
        "slug": "belted-trench-coat",
        "sku": "MDV-W-204",
        "name": "Belted Trench Coat",
        "category": "Women",
        "price": 4899,
        "original_price": 5999,
        "short_description": "Double-breasted storm-flap trench cut in water-resistant organic gabardine.",
        "description": (
            "A modern reinterpretation of the heritage trench featuring storm flaps, belted waist, "
            "adjustable cuff straps, and breathable cotton-twill lining."
        ),
        "fabric_care": "100% Organic Cotton Gabardine · Dry clean recommended",
        "fit_notes": "Relaxed belted fit designed to layer over knitwear.",
        "image_url": _unsplash("photo-1539533018447-63fcce2678e3"),
        "gallery_images": [
            _unsplash("photo-1539533018447-63fcce2678e3"),
            _unsplash("photo-1539109136881-3be0616acf4b"),
        ],
        "badge": "LIMITED",
        "sizes": ["XS", "S", "M", "L"],
        "colors": [
            ("Warm Trench", "#b99c7b", 5),
            ("Midnight", "#1c2029", 6),
        ],
    },
    {
        "slug": "cashmere-touch-lounge-set",
        "sku": "MDV-W-205",
        "name": "Cashmere-Touch Knit Set",
        "category": "Women",
        "price": 3199,
        "original_price": 3899,
        "short_description": "Soft brushed-knit relaxed cardigan and wide trouser ensemble.",
        "description": (
            "Spun from ultra-soft modal-wool blend for cloud-like comfort without losing structure. "
            "Effortlessly transitions from travel to relaxed city errands."
        ),
        "fabric_care": "60% Modal, 30% Nylon, 10% Wool · Hand wash cold flat dry",
        "fit_notes": "Relaxed lounge silhouette.",
        "image_url": _unsplash("photo-1525507119028-ed4c629a60a3"),
        "gallery_images": [
            _unsplash("photo-1525507119028-ed4c629a60a3"),
            _unsplash("photo-1490481651871-ab68de25d43d"),
        ],
        "badge": "ESSENTIAL",
        "sizes": ["XS", "S", "M", "L"],
        "colors": [
            ("Alabaster", "#f0ece3", 9),
            ("Taupe", "#8f8377", 7),
        ],
    },
    {
        "slug": "satin-poplin-wrap-shirt",
        "sku": "MDV-W-206",
        "name": "Satin Poplin Wrap Shirt",
        "category": "Women",
        "price": 1899,
        "original_price": 2299,
        "short_description": "Crisp mercerized cotton poplin wrap blouse with sculptural tie waist.",
        "description": (
            "Architectural shirting with elongated French cuffs, tonal waist tie, and subtle lustre "
            "from high-twist mercerized cotton poplin."
        ),
        "fabric_care": "100% Mercerized Cotton · Machine wash cold · Warm iron",
        "fit_notes": "Adjustable waist wrap. True to size.",
        "image_url": _unsplash("photo-1485968579580-b6d095142e6e"),
        "gallery_images": [
            _unsplash("photo-1485968579580-b6d095142e6e"),
            _unsplash("photo-1509631179647-0177331693ae"),
        ],
        "badge": "",
        "sizes": ["XS", "S", "M", "L"],
        "colors": [
            ("Pure White", "#f7f6f2", 11),
            ("Noir", "#151517", 8),
        ],
    },
    # ==================== KIDS (6) ====================
    {
        "slug": "organic-cotton-kids-set",
        "sku": "MDV-K-301",
        "name": "Organic Cotton Co-Ord Set",
        "category": "Kids",
        "price": 999,
        "original_price": 1299,
        "short_description": "Soft GOTS-certified interlock cotton sweatshirt and jogger duo for active play.",
        "description": (
            "Gentle on skin and built for movement. Made from brushed organic cotton interlock "
            "with an elasticated drawstring waist and reinforced knee stitching."
        ),
        "fabric_care": "100% GOTS Organic Cotton · Machine wash warm · Tumble dry low",
        "fit_notes": "Comfort fit with room for growth.",
        "image_url": _unsplash("photo-1519238263530-99bdd11df2ea"),
        "gallery_images": [
            _unsplash("photo-1519238263530-99bdd11df2ea"),
            _unsplash("photo-1519457431-44ccd64a579b"),
        ],
        "badge": "ESSENTIAL",
        "sizes": ["4-6Y", "6-8Y", "8-10Y", "10-12Y"],
        "colors": [
            ("Sandstone", "#d2c2a8", 12),
            ("Sage", "#7c8b78", 8),
        ],
    },
    {
        "slug": "junior-denim-overshirt",
        "sku": "MDV-K-302",
        "name": "Junior Denim Overshirt",
        "category": "Kids",
        "price": 1299,
        "original_price": 1599,
        "short_description": "Lightweight enzyme-washed cotton denim layer with snap buttons.",
        "description": (
            "An easy layering staple crafted in breathable 8 oz cotton denim with easy-snap closures, "
            "twin chest pockets, and rounded shirttail hems."
        ),
        "fabric_care": "100% Cotton Denim · Machine wash cold with similar colours",
        "fit_notes": "Relaxed layering fit.",
        "image_url": _unsplash("photo-1503919005314-30d93d07d823"),
        "gallery_images": [
            _unsplash("photo-1503919005314-30d93d07d823"),
            _unsplash("photo-1503944583220-79d8926ad5e2"),
        ],
        "badge": "NEW",
        "sizes": ["4-6Y", "6-8Y", "8-10Y", "10-12Y"],
        "colors": [
            ("Indigo Wash", "#3a4d6b", 9),
            ("Slate", "#4e545c", 5),
        ],
    },
    {
        "slug": "kids-linen-weekend-shirt",
        "sku": "MDV-K-303",
        "name": "Junior Linen Weekend Shirt",
        "category": "Kids",
        "price": 1149,
        "original_price": None,
        "short_description": "Airy cotton-linen blend button-down designed for family gatherings and holidays.",
        "description": (
            "Breathable cotton-linen weave that keeps kids cool through warm afternoons, "
            "featuring rolled cuff tabs and soft coconut-shell buttons."
        ),
        "fabric_care": "55% Linen, 45% Cotton · Machine wash gentle",
        "fit_notes": "Easy relaxed cut.",
        "image_url": _unsplash("photo-1518831959646-742c3a14ebf7"),
        "gallery_images": [
            _unsplash("photo-1518831959646-742c3a14ebf7"),
            _unsplash("photo-1622290291468-a28f7a7dc6a8"),
        ],
        "badge": "",
        "sizes": ["4-6Y", "6-8Y", "8-10Y", "10-12Y"],
        "colors": [
            ("Cloud White", "#f4f2ed", 7),
            ("Terracotta", "#a85d44", 4),
        ],
    },
    {
        "slug": "kids-soft-knit-cardigan",
        "sku": "MDV-K-304",
        "name": "Soft Knit Junior Cardigan",
        "category": "Kids",
        "price": 1399,
        "original_price": 1699,
        "short_description": "Chunky waffle-knit organic cotton cardigan with wooden buttons.",
        "description": (
            "Warm yet breathable cotton knitwear crafted without scratchy fibres. "
            "Features front patch pockets and durable ribbed trims."
        ),
        "fabric_care": "100% Organic Cotton Knit · Machine wash cold gentle",
        "fit_notes": "True to age size.",
        "image_url": _unsplash("photo-1522771930-78848d9293e8"),
        "gallery_images": [
            _unsplash("photo-1522771930-78848d9293e8"),
            _unsplash("photo-1519238263530-99bdd11df2ea"),
        ],
        "badge": "NEW",
        "sizes": ["4-6Y", "6-8Y", "8-10Y", "10-12Y"],
        "colors": [
            ("Cream", "#efe8da", 8),
            ("Chestnut", "#7c523b", 6),
        ],
    },
    {
        "slug": "kids-everyday-chino-set",
        "sku": "MDV-K-305",
        "name": "Everyday Chino & Tee Duo",
        "category": "Kids",
        "price": 1099,
        "original_price": 1399,
        "short_description": "Breathable jersey tee paired with stretch pull-on twill shorts.",
        "description": (
            "An easy everyday uniform designed for playground durability and weekend comfort, "
            "with soft elastic waistband and pre-shrunk cotton."
        ),
        "fabric_care": "98% Cotton, 2% Elastane · Machine wash warm",
        "fit_notes": "Relaxed everyday fit.",
        "image_url": _unsplash("photo-1514090458221-65bb69cf63e6"),
        "gallery_images": [
            _unsplash("photo-1514090458221-65bb69cf63e6"),
            _unsplash("photo-1503944583220-79d8926ad5e2"),
        ],
        "badge": "BESTSELLER",
        "sizes": ["4-6Y", "6-8Y", "8-10Y", "10-12Y"],
        "colors": [
            ("Olive", "#556046", 10),
            ("Navy", "#1f2a40", 9),
        ],
    },
    {
        "slug": "kids-studio-varsity-jacket",
        "sku": "MDV-K-306",
        "name": "Studio Varsity Jacket",
        "category": "Kids",
        "price": 1899,
        "original_price": 2399,
        "short_description": "Brushed fleece varsity outer layer with striped rib-knit collar.",
        "description": (
            "Playful heritage proportions in soft 320 GSM cotton fleece with matte snap buttons "
            "and warm jersey-lined side pockets."
        ),
        "fabric_care": "100% Cotton Fleece · Machine wash cold",
        "fit_notes": "Roomy layering fit.",
        "image_url": _unsplash("photo-1622290291468-a28f7a7dc6a8"),
        "gallery_images": [
            _unsplash("photo-1622290291468-a28f7a7dc6a8"),
            _unsplash("photo-1519457431-44ccd64a579b"),
        ],
        "badge": "LIMITED",
        "sizes": ["4-6Y", "6-8Y", "8-10Y", "10-12Y"],
        "colors": [
            ("Charcoal", "#24262b", 5),
            ("Forest", "#2d4234", 4),
        ],
    },
    # ==================== ACCESSORIES (6) ====================
    {
        "slug": "structured-leather-tote",
        "sku": "MDV-A-401",
        "name": "Structured Leather Tote",
        "category": "Accessories",
        "price": 1999,
        "original_price": 2499,
        "short_description": "Full-grain pebbled vegan-friendly leather carryall with magnetic closure.",
        "description": (
            "Minimalist architectural tote engineered for daily carry. Fits a 14-inch laptop, "
            "featuring an internal zip organizer, reinforced base studs, and brushed gold accents."
        ),
        "fabric_care": "Premium Microfiber Pebbled Leather · Wipe clean with damp cloth",
        "fit_notes": "Dimensions: 36cm × 28cm × 13cm.",
        "image_url": _unsplash("photo-1584917865442-de89df76afd3"),
        "gallery_images": [
            _unsplash("photo-1584917865442-de89df76afd3"),
            _unsplash("photo-1590874103328-eac38a683ce7"),
        ],
        "badge": "BESTSELLER",
        "sizes": ["One Size"],
        "colors": [
            ("Noir", "#151515", 8),
            ("Cognac", "#8a5230", 6),
            ("Beige", "#d4c3aa", 0),
        ],
    },
    {
        "slug": "studio-acetate-sunglasses",
        "sku": "MDV-A-402",
        "name": "Studio Acetate Sunglasses",
        "category": "Accessories",
        "price": 1299,
        "original_price": 1599,
        "short_description": "Hand-finished cellulose acetate frames with UV400 polarized lenses.",
        "description": (
            "Sculpted rectangular frames crafted from plant-based cellulose acetate with five-barrel "
            "stainless hinges and anti-reflective UV400 polarized lenses. Includes hard protective case."
        ),
        "fabric_care": "Cellulose Acetate & UV400 Lenses · Clean with included microfiber cloth",
        "fit_notes": "Universal medium bridge fit (52-20-145mm).",
        "image_url": _unsplash("photo-1511499767150-a48a237f0083"),
        "gallery_images": [
            _unsplash("photo-1511499767150-a48a237f0083"),
            _unsplash("photo-1572635196237-14b3f281503f"),
        ],
        "badge": "NEW",
        "sizes": ["One Size"],
        "colors": [
            ("Gloss Black", "#111111", 10),
            ("Tortoise", "#69452c", 4),
        ],
    },
    {
        "slug": "atelier-minimalist-watch",
        "sku": "MDV-A-403",
        "name": "Atelier Minimalist Watch",
        "category": "Accessories",
        "price": 3799,
        "original_price": 4499,
        "short_description": "Brushed 38mm stainless steel dial with sapphire glass and calfskin strap.",
        "description": (
            "Precision Japanese quartz movement housed in an ultra-slim 7mm brushed steel case. "
            "Finished with scratch-resistant sapphire crystal and quick-release stitched strap."
        ),
        "fabric_care": "316L Stainless Steel · 5 ATM water-resistant · Wipe with dry soft cloth",
        "fit_notes": "38mm unisex case diameter. Adjustable 18mm strap.",
        "image_url": _unsplash("photo-1524805444758-089113d48a6d"),
        "gallery_images": [
            _unsplash("photo-1524805444758-089113d48a6d"),
            _unsplash("photo-1627123424574-724758594e93"),
        ],
        "badge": "LIMITED",
        "sizes": ["One Size"],
        "colors": [
            ("Silver / Black", "#232325", 5),
            ("Champagne / Tan", "#b4905c", 4),
        ],
    },
    {
        "slug": "full-grain-cardholder",
        "sku": "MDV-A-404",
        "name": "Full-Grain Bifold Cardholder",
        "category": "Accessories",
        "price": 1499,
        "original_price": 1899,
        "short_description": "Slim RFID-shielded vegetable-tanned leather wallet with 6 card slots.",
        "description": (
            "Hand-burnished edges and saddle-stitched construction make this pocket essential ages "
            "gracefully with a rich natural patina."
        ),
        "fabric_care": "Vegetable-Tanned Full-Grain Leather · Condition annually",
        "fit_notes": "Dimensions: 10.5cm × 8cm × 0.8cm.",
        "image_url": _unsplash("photo-1627123424574-724758594e93"),
        "gallery_images": [
            _unsplash("photo-1627123424574-724758594e93"),
            _unsplash("photo-1584917865442-de89df76afd3"),
        ],
        "badge": "ESSENTIAL",
        "sizes": ["One Size"],
        "colors": [
            ("Espresso", "#3d281e", 12),
            ("Obsidian", "#151517", 10),
        ],
    },
    {
        "slug": "architectural-weekender-bag",
        "sku": "MDV-A-405",
        "name": "Architectural Weekender",
        "category": "Accessories",
        "price": 4299,
        "original_price": 5199,
        "short_description": "Cabin-sized waxed canvas and leather duffle with padded laptop sleeve.",
        "description": (
            "Designed for 48-hour escapes with wide zip opening, detachable webbed shoulder strap, "
            "and water-repellent organic cotton canvas."
        ),
        "fabric_care": "18 oz Waxed Canvas & Full-Grain Trim · Spot clean only",
        "fit_notes": "Capacity: 34L · Cabin overhead compliant.",
        "image_url": _unsplash("photo-1553062407-98eeb64c6a62"),
        "gallery_images": [
            _unsplash("photo-1553062407-98eeb64c6a62"),
            _unsplash("photo-1590874103328-eac38a683ce7"),
        ],
        "badge": "NEW",
        "sizes": ["One Size"],
        "colors": [
            ("Slate", "#2c3138", 7),
            ("Olive", "#49503d", 5),
        ],
    },
    {
        "slug": "sculpted-tortoise-eyewear",
        "sku": "MDV-A-406",
        "name": "Sculpted Tortoise Sunglasses",
        "category": "Accessories",
        "price": 1599,
        "original_price": 1999,
        "short_description": "Warm amber-tortoise keyhole bridge frames with anti-glare tint.",
        "description": (
            "Vintage-inspired rounded silhouette carved from Italian Mazzucchelli acetate "
            "with warm gradient lenses and sculpted nose pads."
        ),
        "fabric_care": "Italian Cellulose Acetate · Microfiber pouch included",
        "fit_notes": "Universal fit (49-21-145mm).",
        "image_url": _unsplash("photo-1572635196237-14b3f281503f"),
        "gallery_images": [
            _unsplash("photo-1572635196237-14b3f281503f"),
            _unsplash("photo-1511499767150-a48a237f0083"),
        ],
        "badge": "",
        "sizes": ["One Size"],
        "colors": [
            ("Amber Tortoise", "#7d5232", 9),
            ("Smoked Noir", "#1b1b1d", 6),
        ],
    },
    # ==================== TRENDING EDIT (3 PER SECTION) ====================
    {
        "slug": "rib-knit-retro-polo",
        "sku": "MDV-M-107",
        "name": "Rib-Knit Retro Polo",
        "category": "Men",
        "price": 1999,
        "original_price": 2499,
        "short_description": "Fine-ribbed cotton-blend Johnny-collar polo with relaxed retro-sport drape.",
        "description": (
            "Woven in a breathable vertical rib knit with a buttonless open Johnny collar, "
            "dropped shoulders, and clean tubular cuffs for effortless modern smart-casual layering."
        ),
        "fabric_care": "70% Organic Cotton, 30% Viscose · Machine wash cold flat dry",
        "fit_notes": "Relaxed modern fit. True to size.",
        "image_url": _unsplash("photo-1586363104862-3a5e2ab60d99"),
        "gallery_images": [
            _unsplash("photo-1586363104862-3a5e2ab60d99"),
            _unsplash("photo-1598033129183-c4f50c736f10"),
        ],
        "badge": "TRENDING",
        "sizes": ["S", "M", "L", "XL"],
        "colors": [
            ("Ecru", "#ece6d8", 10),
            ("Forest", "#2c3d32", 7),
            ("Obsidian", "#161618", 8),
        ],
    },
    {
        "slug": "boxy-utility-overshirt",
        "sku": "MDV-M-108",
        "name": "Boxy Utility Overshirt",
        "category": "Men",
        "price": 2899,
        "original_price": 3499,
        "short_description": "Heavyweight brushed twill overshirt with twin bellows pockets and boxy cut.",
        "description": (
            "Designed to bridge the gap between crisp shirting and light outerwear. "
            "Constructed in 310 GSM enzyme-washed cotton twill with concealed placket snaps."
        ),
        "fabric_care": "100% Brushed Cotton Twill · Machine wash cold",
        "fit_notes": "Boxy relaxed cut designed for layering over tees.",
        "image_url": _unsplash("photo-1620799140408-edc6dcb6d633"),
        "gallery_images": [
            _unsplash("photo-1620799140408-edc6dcb6d633"),
            _unsplash("photo-1521572163474-6864f9cf17ab"),
        ],
        "badge": "TRENDING",
        "sizes": ["S", "M", "L", "XL"],
        "colors": [
            ("Stone Khaki", "#bfb49f", 9),
            ("Slate Blue", "#3d4c5c", 6),
        ],
    },
    {
        "slug": "relaxed-harrington-jacket",
        "sku": "MDV-M-109",
        "name": "Relaxed Harrington Jacket",
        "category": "Men",
        "price": 3999,
        "original_price": 4799,
        "short_description": "Stand-collar zip blouson in water-repellent cotton gabardine with raglans.",
        "description": (
            "A contemporary spin on the heritage blouson featuring a two-button funnel collar, "
            "angled welt pockets, and smooth breathable cotton-check lining."
        ),
        "fabric_care": "65% Cotton, 35% Recycled Nylon · Dry clean or gentle cold wash",
        "fit_notes": "Relaxed cropped silhouette.",
        "image_url": _unsplash("photo-1551488831-00ddcb6c6bd3"),
        "gallery_images": [
            _unsplash("photo-1551488831-00ddcb6c6bd3"),
            _unsplash("photo-1556821840-3a63f95609a7"),
        ],
        "badge": "TRENDING",
        "sizes": ["S", "M", "L", "XL"],
        "colors": [
            ("Espresso", "#3b2a22", 6),
            ("Midnight", "#1a202c", 8),
        ],
    },
    {
        "slug": "oversized-moto-bomber",
        "sku": "MDV-W-207",
        "name": "Oversized Moto Bomber",
        "category": "Women",
        "price": 4699,
        "original_price": 5699,
        "short_description": "Sculptural grained faux-leather bomber with bold 80s-inspired shoulder line.",
        "description": (
            "Statement outerwear crafted from supple matte vegan leather with exaggerated shoulders, "
            "gathered elasticated hem, and brushed antique zip hardware."
        ),
        "fabric_care": "100% Polyurethane Coated Viscose · Wipe clean with damp cloth",
        "fit_notes": "Intentional oversized sculptural fit.",
        "image_url": _unsplash("photo-1551232864-3f0890e580d9"),
        "gallery_images": [
            _unsplash("photo-1551232864-3f0890e580d9"),
            _unsplash("photo-1544441893-675973e31985"),
        ],
        "badge": "TRENDING",
        "sizes": ["XS", "S", "M", "L"],
        "colors": [
            ("Deep Espresso", "#32201b", 6),
            ("Noir", "#141416", 9),
        ],
    },
    {
        "slug": "asymmetric-draped-midi-dress",
        "sku": "MDV-W-208",
        "name": "Asymmetric Draped Midi Dress",
        "category": "Women",
        "price": 3299,
        "original_price": 3999,
        "short_description": "One-shoulder satin-bias evening dress with fluid waterfall side drape.",
        "description": (
            "Cut on the bias for liquid movement, this asymmetric silhouette pairs a sculpted "
            "one-shoulder neckline with an understated side gather and ankle-grazing hem."
        ),
        "fabric_care": "100% EcoVero Satin Viscose · Hand wash cold or dry clean",
        "fit_notes": "Bias-cut skimming fit. True to size.",
        "image_url": _unsplash("photo-1566174053879-31528523f8ae"),
        "gallery_images": [
            _unsplash("photo-1566174053879-31528523f8ae"),
            _unsplash("photo-1572804013309-59a88b7e92f1"),
        ],
        "badge": "TRENDING",
        "sizes": ["XS", "S", "M", "L"],
        "colors": [
            ("Burgundy", "#5c1f29", 5),
            ("Obsidian", "#151517", 8),
        ],
    },
    {
        "slug": "textured-boucle-cardigan",
        "sku": "MDV-W-209",
        "name": "Textured Bouclé Cardigan",
        "category": "Women",
        "price": 2599,
        "original_price": 3199,
        "short_description": "Tactile looped bouclé-knit cropped jacket cardigan with contrast trims.",
        "description": (
            "Textured artisanal bouclé yarn knitted into a polished cropped silhouette featuring "
            "raw-edge braided placket trim and brushed gold dome buttons."
        ),
        "fabric_care": "52% Cotton, 38% Recycled Acrylic, 10% Wool · Hand wash cold flat dry",
        "fit_notes": "Boxy cropped silhouette.",
        "image_url": _unsplash("photo-1434389677669-e08b4cac3105"),
        "gallery_images": [
            _unsplash("photo-1434389677669-e08b4cac3105"),
            _unsplash("photo-1541099649105-f69ad21f3246"),
        ],
        "badge": "TRENDING",
        "sizes": ["XS", "S", "M", "L"],
        "colors": [
            ("Ivory Cream", "#efe9dd", 7),
            ("Charcoal", "#27272a", 6),
        ],
    },
    {
        "slug": "retro-track-coord-set",
        "sku": "MDV-K-307",
        "name": "Retro Track Co-Ord Set",
        "category": "Kids",
        "price": 1499,
        "original_price": 1899,
        "short_description": "Colour-blocked heritage funnel-neck zip top and wide-leg track pants.",
        "description": (
            "Inspired by retro athletic silhouettes, crafted in soft double-knit interlock cotton "
            "with piping seams and comfort-stretch waistband for active days."
        ),
        "fabric_care": "85% Cotton, 15% Recycled Polyester · Machine wash warm",
        "fit_notes": "Relaxed athletic fit.",
        "image_url": _unsplash("photo-1503919545889-aef636e10ad4"),
        "gallery_images": [
            _unsplash("photo-1503919545889-aef636e10ad4"),
            _unsplash("photo-1471286174890-9c112ffca5b4"),
        ],
        "badge": "TRENDING",
        "sizes": ["4-6Y", "6-8Y", "8-10Y", "10-12Y"],
        "colors": [
            ("Forest / Cream", "#2d4537", 9),
            ("Navy / Bone", "#212d42", 8),
        ],
    },
    {
        "slug": "cargo-utility-junior-trousers",
        "sku": "MDV-K-308",
        "name": "Cargo Utility Junior Trousers",
        "category": "Kids",
        "price": 1199,
        "original_price": 1499,
        "short_description": "Wide-leg ripstop cotton cargos with gusseted flap pockets and drawstring waist.",
        "description": (
            "Playground-ready utility trousers featuring reinforced knee pleats, roomy side cargo "
            "pockets, and toggle-adjustable hems for versatile styling."
        ),
        "fabric_care": "100% Cotton Ripstop · Machine wash cold",
        "fit_notes": "Relaxed parachute-inspired leg.",
        "image_url": _unsplash("photo-1519457431-44ccd64a579b"),
        "gallery_images": [
            _unsplash("photo-1519457431-44ccd64a579b"),
            _unsplash("photo-1503944583220-79d8926ad5e2"),
        ],
        "badge": "TRENDING",
        "sizes": ["4-6Y", "6-8Y", "8-10Y", "10-12Y"],
        "colors": [
            ("Moss", "#5c644c", 11),
            ("Sand", "#c8b89d", 7),
        ],
    },
    {
        "slug": "boxy-fleece-junior-hoodie",
        "sku": "MDV-K-309",
        "name": "Boxy Fleece Junior Hoodie",
        "category": "Kids",
        "price": 1299,
        "original_price": 1599,
        "short_description": "Heavyweight 300 GSM brushed organic fleece hoodie with drop shoulders.",
        "description": (
            "Ultra-plush everyday fleece sweatshirt cut in a modern boxy proportion with a "
            "double-layered hood and kangaroo pocket."
        ),
        "fabric_care": "100% Organic Brushed Cotton · Machine wash cold gentle",
        "fit_notes": "Relaxed boxy cut.",
        "image_url": _unsplash("photo-1556821840-3a63f95609a7"),
        "gallery_images": [
            _unsplash("photo-1556821840-3a63f95609a7"),
            _unsplash("photo-1622290291468-a28f7a7dc6a8"),
        ],
        "badge": "TRENDING",
        "sizes": ["4-6Y", "6-8Y", "8-10Y", "10-12Y"],
        "colors": [
            ("Warm Taupe", "#9e8f81", 10),
            ("Charcoal", "#252528", 8),
        ],
    },
    {
        "slug": "slouchy-suede-shoulder-bag",
        "sku": "MDV-A-407",
        "name": "Slouchy Suede Shoulder Bag",
        "category": "Accessories",
        "price": 2799,
        "original_price": 3399,
        "short_description": "Soft hobo shoulder silhouette in velvety faux-suede with knotted strap.",
        "description": (
            "Tactile slouchy carryall crafted for effortless shoulder drape, finished with an "
            "adjustable knotted rope-inspired strap, magnetic top snap, and cotton twill lining."
        ),
        "fabric_care": "Velvet Microfiber Suede · Brush gently with soft suede brush",
        "fit_notes": "Dimensions: 34cm × 26cm × 11cm.",
        "image_url": _unsplash("photo-1548036328-c9fa89d128fa"),
        "gallery_images": [
            _unsplash("photo-1548036328-c9fa89d128fa"),
            _unsplash("photo-1566150905458-1bf1fc113f0d"),
        ],
        "badge": "TRENDING",
        "sizes": ["One Size"],
        "colors": [
            ("Chestnut Suede", "#704229", 7),
            ("Espresso", "#38251e", 6),
        ],
    },
    {
        "slug": "braided-leather-ballet-flats",
        "sku": "MDV-A-408",
        "name": "Braided Leather Ballet Flats",
        "category": "Accessories",
        "price": 2299,
        "original_price": 2799,
        "short_description": "Woven square-toe slip-on flats with cushioned memory-foam footbed.",
        "description": (
            "Artisanal hand-woven uppers meet modern square-toe proportions. Built with a flexible "
            "non-slip outsole and breathable padded insole for all-day city walking."
        ),
        "fabric_care": "Woven Supple Faux-Leather · Wipe clean with dry cloth",
        "fit_notes": "True to UK footwear sizing.",
        "image_url": _unsplash("photo-1604671801908-6f0c6a092c05"),
        "gallery_images": [
            _unsplash("photo-1604671801908-6f0c6a092c05"),
            _unsplash("photo-1543163521-1bf539c55dd2"),
        ],
        "badge": "TRENDING",
        "sizes": ["UK 4", "UK 5", "UK 6", "UK 7"],
        "colors": [
            ("Burgundy", "#5b1f28", 6),
            ("Noir", "#151517", 8),
        ],
    },
    {
        "slug": "sculptural-silver-hoop-set",
        "sku": "MDV-A-409",
        "name": "Sculptural Silver Hoop Set",
        "category": "Accessories",
        "price": 1199,
        "original_price": 1499,
        "short_description": "Oxidised silver-plated organic hoop earrings paired with stackable cuff rings.",
        "description": (
            "Maximalist yet featherlight statement jewelry trio cast in recycled brass with "
            "hypoallergenic titanium posts and tactile brushed-silver finish."
        ),
        "fabric_care": "Recycled Brass with Silver Plating · Store in included anti-tarnish pouch",
        "fit_notes": "Includes 1 pair of 28mm hoops and 2 adjustable open rings.",
        "image_url": _unsplash("photo-1535632066927-ab7c9ab60908"),
        "gallery_images": [
            _unsplash("photo-1535632066927-ab7c9ab60908"),
            _unsplash("photo-1599643478518-a784e5dc4c8f"),
        ],
        "badge": "TRENDING",
        "sizes": ["One Size"],
        "colors": [
            ("Oxidised Silver", "#b8bcc2", 12),
            ("Champagne Gold", "#cbb07a", 9),
        ],
    },
]


def seed_db() -> None:
    """Populate products, variants, and an optional demo customer account if tables are empty."""
    db = get_db()
    existing_products = db.execute("SELECT COUNT(*) AS cnt FROM products").fetchone()["cnt"]
    if existing_products == 0:
        for item in SEED_PRODUCTS:
            gallery = item.get("gallery_images") or [item["image_url"]]
            cur = db.execute(
                """
                INSERT INTO products (
                    slug, sku, name, category, price, original_price,
                    short_description, description, fabric_care, fit_notes,
                    image_url, gallery_images, badge
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    item["slug"],
                    item["sku"],
                    item["name"],
                    item["category"],
                    item["price"],
                    item["original_price"],
                    item["short_description"],
                    item["description"],
                    item["fabric_care"],
                    item["fit_notes"],
                    item["image_url"],
                    json.dumps(gallery),
                    item["badge"],
                ),
            )
            product_id = cur.lastrowid

            for size_idx, size in enumerate(item["sizes"]):
                for color_idx, (color_name, color_hex, base_stock) in enumerate(item["colors"]):
                    if base_stock == 0:
                        variant_stock = 0
                    elif size_idx == len(item["sizes"]) - 1 and color_idx == len(item["colors"]) - 1:
                        variant_stock = max(0, base_stock - 3)
                    else:
                        variant_stock = base_stock
                    sku_variant = f"{item['sku']}-{size.replace('-', '').replace(' ', '')}-{color_name[:3].upper()}"
                    db.execute(
                        """
                        INSERT INTO product_variants (
                            product_id, size, color, color_hex, stock, sku_variant
                        ) VALUES (?, ?, ?, ?, ?, ?)
                        """,
                        (product_id, size, color_name, color_hex, variant_stock, sku_variant),
                    )

    existing_users = db.execute("SELECT COUNT(*) AS cnt FROM users").fetchone()["cnt"]
    if existing_users == 0:
        db.execute(
            """
            INSERT INTO users (
                full_name, email, phone, password_hash,
                default_address_line1, default_address_line2,
                default_city, default_state, default_postal_code
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                "Aarav Mehta",
                "demo@modave.in",
                "9876543210",
                generate_password_hash("Modave@2026"),
                "42 Linking Road, Bandra West",
                "Near National College",
                "Mumbai",
                "Maharashtra",
                "400050",
            ),
        )
    db.commit()
