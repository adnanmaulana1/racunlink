# RacunLink — Rapid Development Prototype

RacunLink membantu affiliate creator membuat mini storefront:
satu link untuk semua produk afiliasi, lengkap dengan tracking klik dan analitik sederhana.

Ini **prototype cepat** dengan stack ringan. Bukan production infrastructure.

## Stack

Python 3 · Flask · Jinja2 · SQLite · SQLAlchemy · Flask-Login · Werkzeug · Tailwind CSS (CDN) · Vanilla JS

## Cara Menjalankan

```bash
cd prototype

# 1. Buat virtual environment
python3 -m venv venv
source venv/bin/activate

# 2. Install requirements
pip install -r requirements.txt

# 3. Jalankan aplikasi
python app.py
```

Database (`racunlink.db`) dan folder upload dibuat otomatis saat pertama kali dijalankan.

## 4. (Opsional) Seed Demo

```bash
python seed.py
```

Ini membuat creator demo lengkap dengan 5 koleksi, 8 produk (gambar placeholder dibuat lokal, tanpa dependensi eksternal), serta data view & klik 20 hari terakhir untuk analitik.

## 5. Demo Credentials

| Role | Email | Password |
|------|-------|----------|
| Demo creator | `demo@racunlink.id` | `demo1234` |

Etalase publik demo: http://localhost:5000/nanmaulana

## 6. Buka di Browser

- Landing page: http://localhost:5000/
- Register: http://localhost:5000/register
- Login: http://localhost:5000/login
- Dashboard (setelah login): http://localhost:5000/dashboard
- Etalase publik: http://localhost:5000/nanmaulana

## Fitur

- Register / Login / Logout (password di-hash dengan Werkzeug)
- Onboarding: username, nama tampilan, bio, kategori
- Dashboard ringkasan: URL etalase, Copy Link, views, klik, CTR, produk teratas
- CRUD produk lengkap: gambar, slug, harga, harga coret, URL afiliasi, CTA, koleksi, aktif/nonaktif, urutan
- Upload gambar: lokal, JPG/PNG/WEBP, maks 5 MB, filename random UUID
- CRUD koleksi: hapus koleksi tidak menghapus produk
- Etalase publik mobile-first: search instan + filter koleksi (Vanilla JS, bekerja bersamaan)
- Tracking klik via `/go/<public_id>` → redirect ke URL afiliasi (URL tidak pernah dari query param)
- Tracking store view: timestamp, referrer, kategori device (tanpa IP, tanpa fingerprinting)
- Analitik: views, klik, CTR, produk teratas, grafik tren 7/30 hari (Chart.js CDN)
- CSRF protection, ownership check di semua operasi, validasi URL afiliasi, safe upload

## yang Disederhanakan

- Tidak ada email verification / password reset
- Tidak ada pagination, search di dashboard, atau fitur "harga asli" (angka) — harga disimpan sebagai string untuk fleksibilitas copy
- Store view dihitung per page load (raw page views, tanpa fingerprinting)
- Database di-recreate otomatis (`db.create_all()`), tanpa migrasi
- Gambar placeholder demo dibuat dengan Python murni (PNG satu warna)
