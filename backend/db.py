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
    # ==================== MEN (12) ====================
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
            "/static/images/editorial/men-beige-corduroy-shirt.webp",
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
            "/static/images/editorial/men-black-belted-biker.webp",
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
        "slug": "wine-corduroy-relaxed-shirt",
        "sku": "MDV-M-105",
        "name": "Wine Corduroy Relaxed-Fit Shirt",
        "category": "Men",
        "price": 1699,
        "original_price": 2199,
        "short_description": "Fine-wale cotton corduroy overshirt in deep burgundy wine with relaxed drape.",
        "description": (
            "Crafted from plush 14-wale organic cotton corduroy with a classic point collar, "
            "tonal horn-effect buttons, and curved hem for effortless layering over knitwear."
        ),
        "fabric_care": "100% Cotton Corduroy · Machine wash cold inside out",
        "fit_notes": "Relaxed fit. Model is 6'1\" wearing size M.",
        "image_url": "/static/images/editorial/men-wine-corduroy-shirt.webp",
        "gallery_images": [
            "/static/images/editorial/men-wine-corduroy-shirt.webp",
            "/static/images/editorial/men-beige-corduroy-shirt.webp",
        ],
        "badge": "NEW",
        "sizes": ["S", "M", "L", "XL"],
        "colors": [
            ("Wine", "#3d121d", 10),
            ("Dark Green", "#172620", 8),
            ("Beige", "#bfa98f", 7),
        ],
    },
    {
        "slug": "dark-green-corduroy-relaxed-shirt",
        "sku": "MDV-M-106",
        "name": "Dark Green Corduroy Relaxed-Fit Shirt",
        "category": "Men",
        "price": 1699,
        "original_price": 2199,
        "short_description": "Deep forest corduroy shirt cut for structured yet relaxed winter layering.",
        "description": (
            "Tailored in soft brushed micro-corduroy with a refined matte finish, single chest pocket, "
            "and adjustable buttoned cuffs."
        ),
        "fabric_care": "100% Cotton Corduroy · Machine wash cold gentle",
        "fit_notes": "Relaxed tailored silhouette.",
        "image_url": "/static/images/editorial/men-green-corduroy-shirt.webp",
        "gallery_images": [
            "/static/images/editorial/men-green-corduroy-shirt.webp",
            "/static/images/editorial/men-green-cotton-shirt.webp",
        ],
        "badge": "NEW",
        "sizes": ["S", "M", "L", "XL"],
        "colors": [
            ("Dark Green", "#172620", 9),
            ("Wine", "#3d121d", 6),
        ],
    },
    {
        "slug": "beige-corduroy-relaxed-shirt",
        "sku": "MDV-M-107",
        "name": "Beige Corduroy Relaxed-Fit Shirt",
        "category": "Men",
        "price": 1699,
        "original_price": 2199,
        "short_description": "Warm sand-beige corduroy button-down styled for versatile tonal layering.",
        "description": (
            "Soft tactile corduroy cut in a modern boxy-relaxed block that pairs cleanly over "
            "ribbed tees and textured knits."
        ),
        "fabric_care": "100% Cotton Corduroy · Machine wash cold",
        "fit_notes": "Relaxed fit. True to size.",
        "image_url": "/static/images/editorial/men-beige-corduroy-shirt.webp",
        "gallery_images": [
            "/static/images/editorial/men-beige-corduroy-shirt.webp",
            "/static/images/editorial/men-wine-corduroy-shirt.webp",
        ],
        "badge": "NEW",
        "sizes": ["S", "M", "L", "XL"],
        "colors": [
            ("Beige", "#bfa98f", 11),
            ("Wine", "#3d121d", 5),
        ],
    },
    {
        "slug": "dark-green-relaxed-cotton-shirt",
        "sku": "MDV-M-108",
        "name": "Dark Green Solid Relaxed-Fit Cotton Shirt",
        "category": "Men",
        "price": 1299,
        "original_price": 1699,
        "short_description": "Crisp enzyme-washed cotton twill shirt with tonal utility chest pocket.",
        "description": (
            "Breathable mid-weight cotton shirting finished for softness and minimal creasing, "
            "ideal tucked into denim or worn open as a light layer."
        ),
        "fabric_care": "100% Combed Cotton · Machine wash cold · Warm iron",
        "fit_notes": "Relaxed everyday fit.",
        "image_url": "/static/images/editorial/men-green-cotton-shirt.webp",
        "gallery_images": [
            "/static/images/editorial/men-green-cotton-shirt.webp",
            "/static/images/editorial/men-green-corduroy-shirt.webp",
        ],
        "badge": "NEW",
        "sizes": ["S", "M", "L", "XL"],
        "colors": [
            ("Dark Green", "#1e302a", 12),
            ("Obsidian", "#141416", 8),
        ],
    },
    {
        "slug": "dark-brown-shearling-leather-jacket",
        "sku": "MDV-M-109",
        "name": "Dark Brown Fur-Collar Faux Leather Jacket",
        "category": "Men",
        "price": 4999,
        "original_price": 5999,
        "short_description": "Heritage aviator-inspired faux-leather blouson with plush shearling collar.",
        "description": (
            "Structured matte-grain vegan leather jacket elevated with a tonal faux-shearling collar, "
            "heavyweight metal zip closure, and warm quilted interior lining."
        ),
        "fabric_care": "100% Polyurethane Coated Shell · Wipe clean with damp cloth",
        "fit_notes": "Relaxed aviator fit for winter layering.",
        "image_url": "/static/images/editorial/men-brown-shearling-leather.webp",
        "gallery_images": [
            "/static/images/editorial/men-brown-shearling-leather.webp",
            "/static/images/editorial/men-brown-textured-bomber.webp",
        ],
        "badge": "TRENDING",
        "sizes": ["S", "M", "L", "XL"],
        "colors": [
            ("Dark Brown", "#36261d", 6),
            ("Black", "#151517", 5),
        ],
    },
    {
        "slug": "black-shearling-bomber-jacket",
        "sku": "MDV-M-110",
        "name": "Black Fur-Collar Relaxed-Fit Jacket",
        "category": "Men",
        "price": 3499,
        "original_price": 4299,
        "short_description": "Varsity-accented faux-leather bomber topped with contrast cream shearling collar.",
        "description": (
            "Contemporary streetwear outerwear featuring embroidered atelier patches, ribbed cuffs, "
            "and a plush detachable-look cream faux-fur collar."
        ),
        "fabric_care": "100% Polyurethane Coated Viscose · Spot clean only",
        "fit_notes": "Boxy relaxed fit.",
        "image_url": "/static/images/editorial/men-black-shearling-bomber.webp",
        "gallery_images": [
            "/static/images/editorial/men-black-shearling-bomber.webp",
            "/static/images/editorial/men-black-belted-biker.webp",
        ],
        "badge": "TRENDING",
        "sizes": ["S", "M", "L", "XL"],
        "colors": [
            ("Black / Cream", "#19191b", 7),
        ],
    },
    {
        "slug": "dark-brown-textured-bomber-jacket",
        "sku": "MDV-M-111",
        "name": "Dark Brown Textured Faux-Leather Bomber",
        "category": "Men",
        "price": 2999,
        "original_price": 3699,
        "short_description": "Distressed-grain dark brown flight bomber with tonal collar trim.",
        "description": (
            "Sleek boxy flight jacket cut from supple textured faux-leather with slant welt pockets, "
            "elasticated hem, and effortless vintage character."
        ),
        "fabric_care": "100% Polyurethane Shell · Wipe clean with dry soft cloth",
        "fit_notes": "Relaxed cropped silhouette.",
        "image_url": "/static/images/editorial/men-brown-textured-bomber.webp",
        "gallery_images": [
            "/static/images/editorial/men-brown-textured-bomber.webp",
            "/static/images/editorial/men-brown-shearling-leather.webp",
        ],
        "badge": "TRENDING",
        "sizes": ["S", "M", "L", "XL"],
        "colors": [
            ("Dark Brown", "#3a2923", 8),
            ("Obsidian", "#161618", 6),
        ],
    },
    {
        "slug": "black-solid-belted-biker-jacket",
        "sku": "MDV-M-112",
        "name": "Black Solid Faux-Leather Biker Jacket",
        "category": "Men",
        "price": 3499,
        "original_price": 4199,
        "short_description": "High-collar architectural moto jacket with asymmetrical zip pocket and belted hem.",
        "description": (
            "Sharp minimalist moto silhouette featuring an oversized funnel zip collar, "
            "curved chest pocket hardware, and buckled waist belt."
        ),
        "fabric_care": "100% Polyurethane Coated Shell · Spot clean only",
        "fit_notes": "Relaxed structured fit.",
        "image_url": "/static/images/editorial/men-black-belted-biker.webp",
        "gallery_images": [
            "/static/images/editorial/men-black-belted-biker.webp",
            "/static/images/editorial/men-black-shearling-bomber.webp",
        ],
        "badge": "TRENDING",
        "sizes": ["S", "M", "L", "XL"],
        "colors": [
            ("Jet Black", "#121214", 9),
        ],
    },
    # ==================== WOMEN (12) ====================
    {
        "slug": "women-black-faux-leather-biker",
        "sku": "MDV-W-201",
        "name": "Black Faux-Leather Biker Jacket",
        "category": "Women",
        "price": 2299,
        "original_price": 2899,
        "short_description": "Classic notched-lapel moto jacket in supple grained black faux leather.",
        "description": (
            "Architectural biker silhouette finished with tonal snap lapels, zipped cuffs, "
            "and adjustable side waist tabs for sharp day-to-night styling."
        ),
        "fabric_care": "100% Polyurethane Coated Viscose · Wipe clean with damp cloth",
        "fit_notes": "Tailored relaxed fit. True to size.",
        "image_url": "/static/images/editorial/women-black-biker-jacket.webp",
        "gallery_images": [
            "/static/images/editorial/women-black-biker-jacket.webp",
            "/static/images/editorial/women-black-tailored-biker.webp",
        ],
        "badge": "NEW",
        "sizes": ["XS", "S", "M", "L"],
        "colors": [
            ("Obsidian", "#141416", 10),
            ("Burgundy", "#4a1c24", 6),
        ],
    },
    {
        "slug": "women-black-solid-biker",
        "sku": "MDV-W-202",
        "name": "Black Solid Faux-Leather Biker Jacket",
        "category": "Women",
        "price": 2299,
        "original_price": 2899,
        "short_description": "Clean cropped moto silhouette crafted to pair with high-waisted denim and trousers.",
        "description": (
            "Minimalist matte-sheen leather-effect jacket with structured shoulders, "
            "full satin lining, and sleek silver-tone zip hardware."
        ),
        "fabric_care": "100% Polyurethane Coated Shell · Spot clean only",
        "fit_notes": "Slightly cropped waist length.",
        "image_url": "/static/images/editorial/women-black-tailored-biker.webp",
        "gallery_images": [
            "/static/images/editorial/women-black-tailored-biker.webp",
            "/static/images/editorial/women-black-biker-jacket.webp",
        ],
        "badge": "BESTSELLER",
        "sizes": ["XS", "S", "M", "L"],
        "colors": [
            ("Noir", "#151517", 9),
        ],
    },
    {
        "slug": "women-burgundy-leather-jacket",
        "sku": "MDV-W-203",
        "name": "Burgundy Faux-Leather Collar Jacket",
        "category": "Women",
        "price": 2299,
        "original_price": 2799,
        "short_description": "Deep oxblood-burgundy cropped jacket with minimalist snap-front placket.",
        "description": (
            "Rich seasonal burgundy outerwear cut in a relaxed boxy block with point collar, "
            "concealed press-stud closure, and angled welt pockets."
        ),
        "fabric_care": "100% Polyurethane Coated Viscose · Wipe clean",
        "fit_notes": "Boxy modern fit.",
        "image_url": "/static/images/editorial/women-burgundy-leather-jacket.webp",
        "gallery_images": [
            "/static/images/editorial/women-burgundy-leather-jacket.webp",
            "/static/images/editorial/women-brown-textured-biker.webp",
        ],
        "badge": "TRENDING",
        "sizes": ["XS", "S", "M", "L"],
        "colors": [
            ("Burgundy", "#471921", 8),
            ("Dark Brown", "#38241d", 5),
        ],
    },
    {
        "slug": "women-dark-brown-textured-biker",
        "sku": "MDV-W-204",
        "name": "Dark Brown Textured Faux-Leather Biker",
        "category": "Women",
        "price": 2299,
        "original_price": 2799,
        "short_description": "High-gloss crinkled espresso biker jacket with wide buckled waist belt.",
        "description": (
            "Textured espresso leather-effect jacket detailed with asymmetrical diagonal zip, "
            "notched collar snaps, and statement buckle belt."
        ),
        "fabric_care": "100% Polyurethane Shell · Wipe clean with dry cloth",
        "fit_notes": "Tailored silhouette.",
        "image_url": "/static/images/editorial/women-brown-textured-biker.webp",
        "gallery_images": [
            "/static/images/editorial/women-brown-textured-biker.webp",
            "/static/images/editorial/women-burgundy-leather-jacket.webp",
        ],
        "badge": "TRENDING",
        "sizes": ["XS", "S", "M", "L"],
        "colors": [
            ("Dark Brown", "#36221b", 7),
        ],
    },
    {
        "slug": "women-ivory-faux-fur-jacket",
        "sku": "MDV-W-205",
        "name": "Ivory Faux-Fur Frog-Fastening Jacket",
        "category": "Women",
        "price": 2599,
        "original_price": 3299,
        "short_description": "Cloud-soft ivory plush faux-fur jacket accented with contrast frog clasps.",
        "description": (
            "Opulent cropped winter layer spun in ultra-plush ivory faux fur with tailored "
            "contrast piping and artisanal frog-knot front fastenings."
        ),
        "fabric_care": "100% Recycled Polyester Faux Fur · Dry clean only",
        "fit_notes": "Cropped voluminous fit.",
        "image_url": "/static/images/editorial/women-ivory-faux-fur.webp",
        "gallery_images": [
            "/static/images/editorial/women-ivory-faux-fur.webp",
            "/static/images/editorial/women-offwhite-crop-jacket.webp",
        ],
        "badge": "NEW",
        "sizes": ["XS", "S", "M", "L"],
        "colors": [
            ("Ivory", "#f4f1ea", 8),
        ],
    },
    {
        "slug": "women-beige-patterned-faux-fur",
        "sku": "MDV-W-206",
        "name": "Beige Patterned Faux-Fur Jacket",
        "category": "Women",
        "price": 2599,
        "original_price": 3299,
        "short_description": "Tactile tipped-beige faux-fur coat with cozy funnel collar and hidden hooks.",
        "description": (
            "Statement cold-weather layer crafted in rich multi-tonal beige faux fur with "
            "concealed hook-and-eye closures and smooth satin lining."
        ),
        "fabric_care": "100% Polyester Faux Fur · Dry clean recommended",
        "fit_notes": "Relaxed hip-length cut.",
        "image_url": "/static/images/editorial/women-beige-animal-faux-fur.webp",
        "gallery_images": [
            "/static/images/editorial/women-beige-animal-faux-fur.webp",
            "/static/images/editorial/women-espresso-faux-fur.webp",
        ],
        "badge": "NEW",
        "sizes": ["XS", "S", "M", "L"],
        "colors": [
            ("Warm Beige", "#b89f85", 7),
            ("Dark Brown", "#442c1d", 6),
        ],
    },
    {
        "slug": "women-espresso-faux-fur-jacket",
        "sku": "MDV-W-207",
        "name": "Dark Brown Plush Faux-Fur Jacket",
        "category": "Women",
        "price": 2599,
        "original_price": 3299,
        "short_description": "Rich espresso-brown faux-fur short coat with sculpted notched collar.",
        "description": (
            "Plush deep-brown outerwear designed to anchor relaxed wide-leg denim or evening "
            "tailoring with effortless Aspen glamour."
        ),
        "fabric_care": "100% Polyester Faux Fur · Dry clean only",
        "fit_notes": "Relaxed fit. True to size.",
        "image_url": "/static/images/editorial/women-espresso-faux-fur.webp",
        "gallery_images": [
            "/static/images/editorial/women-espresso-faux-fur.webp",
            "/static/images/editorial/women-brown-suede-coat.webp",
        ],
        "badge": "NEW",
        "sizes": ["XS", "S", "M", "L"],
        "colors": [
            ("Dark Brown", "#442c1d", 8),
        ],
    },
    {
        "slug": "women-brown-longline-suede-coat",
        "sku": "MDV-W-208",
        "name": "Brown Double-Breasted Longline Suede Coat",
        "category": "Women",
        "price": 3499,
        "original_price": 4499,
        "short_description": "Full-length shearling-trimmed faux-suede overcoat with dramatic lapels.",
        "description": (
            "Elongated winter statement coat combining velvety chestnut faux-suede exterior "
            "with plush shearling-lined lapels, cuffs, and deep welt pockets."
        ),
        "fabric_care": "100% Polyester Faux Suede & Shearling · Dry clean only",
        "fit_notes": "Longline relaxed silhouette.",
        "image_url": "/static/images/editorial/women-brown-suede-coat.webp",
        "gallery_images": [
            "/static/images/editorial/women-brown-suede-coat.webp",
            "/static/images/editorial/women-espresso-faux-fur.webp",
        ],
        "badge": "LIMITED",
        "sizes": ["XS", "S", "M", "L"],
        "colors": [
            ("Chestnut", "#6e4c36", 6),
        ],
    },
    {
        "slug": "women-noir-faux-leather-bomber",
        "sku": "MDV-W-209",
        "name": "Noir Oversized Faux-Leather Bomber",
        "category": "Women",
        "price": 1999,
        "original_price": 2599,
        "short_description": "Voluminous dropped-shoulder leather-effect bomber with gathered cuffs.",
        "description": (
            "Architectural cropped bomber cut in matte charcoal-noir vegan leather featuring "
            "generous raglan sleeves, stand collar, and elasticated blouson hem."
        ),
        "fabric_care": "100% Polyurethane Coated Shell · Wipe clean with damp cloth",
        "fit_notes": "Oversized cropped fit.",
        "image_url": "/static/images/editorial/women-noir-leather-bomber.webp",
        "gallery_images": [
            "/static/images/editorial/women-noir-leather-bomber.webp",
            "/static/images/editorial/women-black-stripe-biker.webp",
        ],
        "badge": "TRENDING",
        "sizes": ["XS", "S", "M", "L"],
        "colors": [
            ("Charcoal Noir", "#26282a", 10),
        ],
    },
    {
        "slug": "women-black-stripe-biker-jacket",
        "sku": "MDV-W-210",
        "name": "Black Stripe-Detailed Biker Jacket",
        "category": "Women",
        "price": 1999,
        "original_price": 2499,
        "short_description": "Motorsport-inspired cropped leather-effect jacket with ivory & crimson stripes.",
        "description": (
            "Sleek cafe-racer silhouette featuring snap-tab band collar, crisp contrast chest "
            "and sleeve racing stripes, and tailored cropped hem."
        ),
        "fabric_care": "100% Polyurethane Coated Viscose · Spot clean only",
        "fit_notes": "Cropped fitted silhouette.",
        "image_url": "/static/images/editorial/women-black-stripe-biker.webp",
        "gallery_images": [
            "/static/images/editorial/women-black-stripe-biker.webp",
            "/static/images/editorial/women-brown-stripe-biker.webp",
        ],
        "badge": "TRENDING",
        "sizes": ["XS", "S", "M", "L"],
        "colors": [
            ("Black / Crimson", "#26282b", 9),
            ("Dark Brown / Ivory", "#45332b", 7),
        ],
    },
    {
        "slug": "women-brown-stripe-biker-jacket",
        "sku": "MDV-W-211",
        "name": "Dark Brown Stripe-Detailed Biker Jacket",
        "category": "Women",
        "price": 1999,
        "original_price": 2499,
        "short_description": "Espresso moto-racing cropped jacket accented with bold ivory stripe panels.",
        "description": (
            "Sport-tailored vegan leather jacket combining rich dark brown body panels with "
            "contrast ivory piping and snap collar tab."
        ),
        "fabric_care": "100% Polyurethane Coated Viscose · Wipe clean",
        "fit_notes": "Slim cropped moto fit.",
        "image_url": "/static/images/editorial/women-brown-stripe-biker.webp",
        "gallery_images": [
            "/static/images/editorial/women-brown-stripe-biker.webp",
            "/static/images/editorial/women-black-stripe-biker.webp",
        ],
        "badge": "TRENDING",
        "sizes": ["XS", "S", "M", "L"],
        "colors": [
            ("Dark Brown", "#45332b", 8),
        ],
    },
    {
        "slug": "women-offwhite-solid-crop-jacket",
        "sku": "MDV-W-212",
        "name": "Off-White Solid Crop Jacket",
        "category": "Women",
        "price": 1999,
        "original_price": 2499,
        "short_description": "Sculpted ivory wool-touch cropped jacket with stand funnel collar.",
        "description": (
            "Clean minimalist outerwear in brushed ivory twill featuring raglan sleeves, "
            "single tonal horn button, and crisp architectural proportions."
        ),
        "fabric_care": "80% Polyester, 20% Viscose · Dry clean recommended",
        "fit_notes": "Boxy cropped fit.",
        "image_url": "/static/images/editorial/women-offwhite-crop-jacket.webp",
        "gallery_images": [
            "/static/images/editorial/women-offwhite-crop-jacket.webp",
            "/static/images/editorial/women-ivory-faux-fur.webp",
        ],
        "badge": "ESSENTIAL",
        "sizes": ["XS", "S", "M", "L"],
        "colors": [
            ("Off-White", "#e9e5dc", 11),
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
    # ==================== TRENDING EDIT (KIDS & ACCESSORIES) ====================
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
