import os
import random
import struct
import zlib
from datetime import datetime, timedelta

from app import UPLOAD_DIR, app
from models import (
    Collection,
    Product,
    ProductClick,
    StoreView,
    Storefront,
    User,
    db,
    generate_public_id,
)


def make_png(width, height, rgb):
    def chunk(ctype, data):
        c = ctype + data
        return struct.pack(">I", len(data)) + c + struct.pack(">I", zlib.crc32(c))

    def raw_row(color):
        return b"\x00" + bytes(color) * width

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    raw = b"".join(raw_row(rgb) for _ in range(height))
    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", ihdr)
        + chunk(b"IDAT", zlib.compress(raw))
        + chunk(b"IEND", b"")
    )


DEMO = {
    "email": "demo@racunlink.id",
    "password": "demo1234",
    "username": "nanmaulana",
    "display_name": "Nana Maulana",
    "bio": "Kumpulan barang bagus yang wajib kamu punya. Semua sudah saya racun sendiri, dijamin bikin ngiler.",
    "primary_category": "Gadget & Lifestyle",
    "collections": [
        ("Lagi Viral", "lagi-viral", 0),
        ("Otomotif", "otomotif", 1),
        ("Rumah", "rumah", 2),
        ("Gadget", "gadget", 3),
        ("Di Bawah 50K", "di-bawah-50k", 4),
    ],
    "products": [
        {
            "name": "TWS Earphone Bluetooth Pro",
            "price": "Rp 149.000",
            "old_price": "Rp 299.000",
            "cta_text": "Beli Sekarang",
            "affiliate_url": "https://shopee.co.id/example-tws-earphone",
            "collection": "Gadget",
            "color": (168, 85, 247),
        },
        {
            "name": "Charger GaN 65W Fast Charging",
            "price": "Rp 179.000",
            "old_price": "Rp 250.000",
            "cta_text": "Beli Sekarang",
            "affiliate_url": "https://tokopedia.link/example-gan65",
            "collection": "Gadget",
            "color": (217, 70, 239),
        },
        {
            "name": "Handsfree Motor Tahan Air",
            "price": "Rp 45.000",
            "old_price": "",
            "cta_text": "Cek Harga",
            "affiliate_url": "https://shopee.co.id/example-handsfree-motor",
            "collection": "Otomotif",
            "color": (59, 130, 246),
        },
        {
            "name": "Cover Jok Motor Universal",
            "price": "Rp 89.000",
            "old_price": "Rp 120.000",
            "cta_text": "Beli Sekarang",
            "affiliate_url": "https://shopee.co.id/example-jok-motor",
            "collection": "Otomotif",
            "color": (14, 165, 233),
        },
        {
            "name": "Lampu LED Strip USB",
            "price": "Rp 38.000",
            "old_price": "",
            "cta_text": "Cek Harga",
            "affiliate_url": "https://tokopedia.link/example-led-strip",
            "collection": "Rumah",
            "color": (250, 204, 21),
        },
        {
            "name": "Organizer Meja Kayu Premium",
            "price": "Rp 99.000",
            "old_price": "Rp 150.000",
            "cta_text": "Beli Sekarang",
            "affiliate_url": "https://shopee.co.id/example-organizer",
            "collection": "Rumah",
            "color": (180, 83, 9),
        },
        {
            "name": "Skincare Vitamin C Brightening",
            "price": "Rp 47.000",
            "old_price": "Rp 75.000",
            "cta_text": "Beli Sekarang",
            "affiliate_url": "https://blibli.com/example-skincare",
            "collection": "Di Bawah 50K",
            "color": (244, 114, 182),
        },
        {
            "name": "Botol Minum 1L Anti Tumpah",
            "price": "Rp 35.000",
            "old_price": "",
            "cta_text": "Cek Harga",
            "affiliate_url": "https://shopee.co.id/example-botol-minum",
            "collection": "Di Bawah 50K",
            "color": (34, 197, 94),
        },
    ],
}


def seed():
    with app.app_context():
        existing = User.query.filter_by(email=DEMO["email"]).first()
        if existing:
            print("Demo user already exists. Skipping.")
            return

        user = User(email=DEMO["email"])
        user.set_password(DEMO["password"])
        db.session.add(user)
        db.session.flush()

        sf = Storefront(
            user_id=user.id,
            username=DEMO["username"],
            display_name=DEMO["display_name"],
            bio=DEMO["bio"],
            primary_category=DEMO["primary_category"],
        )
        db.session.add(sf)
        db.session.flush()

        os.makedirs(UPLOAD_DIR, exist_ok=True)

        coll_map = {}
        for name, slug, sort_order in DEMO["collections"]:
            coll = Collection(
                storefront_id=sf.id,
                name=name,
                slug=slug,
                sort_order=sort_order,
            )
            db.session.add(coll)
            coll_map[name] = coll

        products = []
        for i, p in enumerate(DEMO["products"]):
            filename = f"seed-{i + 1}.png"
            with open(os.path.join(UPLOAD_DIR, filename), "wb") as f:
                f.write(make_png(600, 600, p["color"]))
            slug = "-".join(p["name"].lower().split())[:60]
            slug = slug.replace("&", "").replace(",", "").replace("+", "plus").strip("-")
            product = Product(
                storefront_id=sf.id,
                collection_id=coll_map[p["collection"]].id,
                public_id=generate_public_id(),
                name=p["name"],
                slug=slug,
                price=p["price"],
                old_price=p["old_price"] or None,
                affiliate_url=p["affiliate_url"],
                cta_text=p["cta_text"],
                image_filename=filename,
                active=True,
                sort_order=i,
            )
            db.session.add(product)
            products.append(product)

        db.session.flush()

        now = datetime.utcnow()
        rng = random.Random(42)
        devices = ["mobile", "mobile", "mobile", "desktop", "tablet"]
        for days_ago in range(20, -1, -1):
            day = now - timedelta(days=days_ago)
            n_views = rng.randint(3, 12) if days_ago > 0 else 0
            for _ in range(n_views):
                ts = day.replace(hour=rng.randint(8, 22), minute=rng.randint(0, 59))
                db.session.add(StoreView(
                    storefront_id=sf.id,
                    referrer="https://tiktok.com/@nanmaulana",
                    device=rng.choice(devices),
                    created_at=ts,
                ))
            n_clicks = rng.randint(0, 4) if days_ago > 0 else 0
            for _ in range(n_clicks):
                product = rng.choice(products)
                ts = day.replace(hour=rng.randint(8, 22), minute=rng.randint(0, 59))
                db.session.add(ProductClick(
                    product_id=product.id,
                    storefront_id=sf.id,
                    referrer="https://tiktok.com/@nanmaulana",
                    device=rng.choice(devices),
                    created_at=ts,
                ))

        db.session.commit()
        print("✓ Demo data created:")
        print(f"  Email:    {DEMO['email']}")
        print(f"  Password: {DEMO['password']}")
        print(f"  Storefront: http://localhost:5000/{DEMO['username']}")


if __name__ == "__main__":
    seed()