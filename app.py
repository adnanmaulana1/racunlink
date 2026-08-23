import os
import re
import secrets
import uuid
from datetime import datetime, timedelta
from functools import wraps
from urllib.parse import urlparse

from flask import (
    Flask,
    abort,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from flask_login import (
    LoginManager,
    current_user,
    login_required,
    login_user,
    logout_user,
)
from werkzeug.utils import secure_filename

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

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
UPLOAD_DIR = os.path.join(BASE_DIR, "static", "uploads", "products")
ALLOWED_EXT = {"jpeg", "jpg", "png", "webp"}
MAX_FILE_SIZE = 5 * 1024 * 1024

RESERVED_USERNAMES = {
    "dashboard", "login", "register", "logout", "go", "static",
    "api", "admin", "onboarding", "auth", "uploads", "css", "js",
    "favicon", "robots", "sitemap", "health", "status", "settings",
    "store", "etalase", "racunlink", "www", "mail", "support",
    "help", "privacy", "terms", "about", "contact",
}

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "racunlink-dev-key-change-in-prod")
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///" + os.path.join(BASE_DIR, "racunlink.db")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["MAX_CONTENT_LENGTH"] = MAX_FILE_SIZE

db.init_app(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"
login_manager.login_message = "Silakan masuk terlebih dahulu."
login_manager.login_message_category = "info"


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


def csrf_token():
    if "csrf_token" not in session:
        session["csrf_token"] = secrets.token_hex(32)
    return session["csrf_token"]


app.jinja_env.globals["csrf_token"] = csrf_token


@app.before_request
def csrf_protect():
    if request.method == "POST":
        exclude = ["static"]
        endpoint = request.endpoint or ""
        if endpoint in exclude or endpoint.startswith("static"):
            return
        token = request.form.get("csrf_token") or request.headers.get("X-CSRF-Token", "")
        if not token or not secrets.compare_digest(token, session.get("csrf_token", "")):
            abort(400, "CSRF token tidak valid. Silakan refresh halaman.")


def slugify(text):
    text = text.lower().strip()
    text = re.sub(r"[^a-z0-9\s\-]", "", text)
    text = re.sub(r"[\s\-]+", "-", text)
    return text.strip("-") or "untitled"


def unique_slug(model, storefront_id, base, exclude_id=None):
    slug = base
    counter = 1
    while True:
        q = model.query.filter_by(slug=slug, storefront_id=storefront_id)
        if exclude_id:
            q = q.filter(model.id != exclude_id)
        if not q.first():
            return slug
        slug = f"{base}-{counter}"
        counter += 1


def owner_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if not current_user.is_authenticated:
            abort(401)
        if not current_user.storefront:
            return redirect(url_for("onboarding"))
        return f(*args, **kwargs)
    return wrapper


def classify_device(ua_string):
    ua = ua_string.lower() if ua_string else ""
    if any(k in ua for k in ("mobile", "android", "iphone", "phone")):
        return "mobile"
    if any(k in ua for k in ("tablet", "ipad")):
        return "tablet"
    return "desktop"


def save_upload(file_storage):
    if not file_storage or not file_storage.filename:
        return None
    orig = file_storage.filename
    ext = orig.rsplit(".", 1)[-1].lower() if "." in orig else ""
    if ext not in ALLOWED_EXT:
        flash("Format gambar tidak didukung. Gunakan jpeg, jpg, png, atau webp.", "error")
        return None
    data = file_storage.read()
    if len(data) > MAX_FILE_SIZE:
        flash("Ukuran gambar maksimal 5 MB.", "error")
        return None
    filename = uuid.uuid4().hex + "." + ext
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    with open(os.path.join(UPLOAD_DIR, filename), "wb") as f:
        f.write(data)
    return filename


def validate_affiliate_url(url):
    if not url:
        return False
    parsed = urlparse(url)
    return parsed.scheme in ("http", "https") and bool(parsed.netloc)


def is_safe_redirect(url):
    if not url:
        return False
    parsed = urlparse(url)
    return parsed.scheme in ("http", "https") and bool(parsed.netloc)


def get_analytics(storefront, days):
    since = datetime.utcnow() - timedelta(days=days)
    dates = []
    for i in range(days, -1, -1):
        d = (datetime.utcnow() - timedelta(days=i)).date()
        dates.append(d)

    daily_views = {}
    daily_clicks = {}
    for d in dates:
        day_start = datetime(d.year, d.month, d.day)
        day_end = day_start + timedelta(days=1)
        views = StoreView.query.filter(
            StoreView.storefront_id == storefront.id,
            StoreView.created_at >= day_start,
            StoreView.created_at < day_end,
        ).count()
        clicks = ProductClick.query.filter(
            ProductClick.storefront_id == storefront.id,
            ProductClick.created_at >= day_start,
            ProductClick.created_at < day_end,
        ).count()
        daily_views[d.isoformat()] = views
        daily_clicks[d.isoformat()] = clicks

    total_views = sum(daily_views.values())
    total_clicks = sum(daily_clicks.values())
    ctr = round(total_clicks / total_views * 100, 1) if total_views > 0 else 0

    top_products = (
        db.session.query(
            Product,
            db.func.count(ProductClick.id).label("click_count"),
        )
        .outerjoin(ProductClick, ProductClick.product_id == Product.id)
        .filter(Product.storefront_id == storefront.id, ProductClick.created_at >= since)
        .group_by(Product.id)
        .order_by(db.desc("click_count"))
        .limit(5)
        .all()
    )

    return {
        "total_views": total_views,
        "total_clicks": total_clicks,
        "ctr": ctr,
        "daily_views": daily_views,
        "daily_clicks": daily_clicks,
        "top_products": top_products,
    }


def get_ringkasan(storefront):
    views = StoreView.query.filter_by(storefront_id=storefront.id).count()
    clicks = ProductClick.query.filter_by(storefront_id=storefront.id).count()
    ctr = round(clicks / views * 100, 1) if views > 0 else 0
    top_products = (
        db.session.query(Product, db.func.count(ProductClick.id).label("click_count"))
        .outerjoin(ProductClick, ProductClick.product_id == Product.id)
        .filter(Product.storefront_id == storefront.id)
        .group_by(Product.id)
        .order_by(db.desc("click_count"))
        .limit(5)
        .all()
    )
    return {
        "views": views,
        "clicks": clicks,
        "ctr": ctr,
        "top_products": top_products,
    }


# ─── Landing Page ───────────────────────────────────────────────


@app.route("/")
def landing():
    if current_user.is_authenticated and current_user.storefront:
        return redirect(url_for("dashboard"))
    return render_template("landing.html")


# ─── Auth ────────────────────────────────────────────────────────


@app.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard"))
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        if not email or not password:
            flash("Email dan password wajib diisi.", "error")
            return render_template("auth/register.html")
        if len(password) < 6:
            flash("Password minimal 6 karakter.", "error")
            return render_template("auth/register.html")
        if User.query.filter_by(email=email).first():
            flash("Email sudah terdaftar.", "error")
            return render_template("auth/register.html")
        user = User(email=email)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        login_user(user)
        flash("Akun berhasil dibuat! Yuk lengkapi etalase kamu.", "success")
        return redirect(url_for("onboarding"))
    return render_template("auth/register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard"))
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        user = User.query.filter_by(email=email).first()
        if not user or not user.check_password(password):
            flash("Email atau password salah.", "error")
            return render_template("auth/login.html")
        login_user(user)
        next_url = request.form.get("next", "")
        if next_url and is_safe_redirect(next_url):
            return redirect(next_url)
        if user.storefront:
            return redirect(url_for("dashboard"))
        return redirect(url_for("onboarding"))
    return render_template("auth/login.html", next=request.args.get("next", ""))


@app.route("/logout", methods=["POST"])
def logout():
    logout_user()
    session.clear()
    flash("Kamu berhasil keluar.", "info")
    return redirect(url_for("landing"))


# ─── Onboarding ─────────────────────────────────────────────────


@app.route("/onboarding", methods=["GET", "POST"])
@login_required
def onboarding():
    if current_user.storefront:
        return redirect(url_for("dashboard"))
    if request.method == "POST":
        username = request.form.get("username", "").strip().lower()
        display_name = request.form.get("display_name", "").strip()
        bio = request.form.get("bio", "").strip()
        primary_category = request.form.get("primary_category", "").strip()
        errors = []
        if not username or not re.match(r"^[a-z0-9_-]{3,30}$", username):
            errors.append("Username 3-30 karakter, hanya huruf kecil, angka, underscore, dan hyphen.")
        if username in RESERVED_USERNAMES:
            errors.append("Username ini tidak tersedia.")
        if Storefront.query.filter_by(username=username).first():
            errors.append("Username sudah digunakan.")
        if not display_name:
            errors.append("Nama tampilan wajib diisi.")
        if errors:
            for e in errors:
                flash(e, "error")
            return render_template("onboarding.html", username=username, display_name=display_name, bio=bio, primary_category=primary_category)
        sf = Storefront(
            user_id=current_user.id,
            username=username,
            display_name=display_name,
            bio=bio,
            primary_category=primary_category,
        )
        db.session.add(sf)
        db.session.commit()
        flash("Etalase berhasil dibuat! Selamat datang di RacunLink.", "success")
        return redirect(url_for("dashboard"))
    return render_template("onboarding.html")


# ─── Dashboard ──────────────────────────────────────────────────


@app.route("/dashboard")
@login_required
@owner_required
def dashboard():
    sf = current_user.storefront
    data = get_ringkasan(sf)
    return render_template("dashboard/index.html", data=data, sf=sf)


@app.route("/dashboard/products")
@login_required
@owner_required
def dashboard_products():
    sf = current_user.storefront
    products = Product.query.filter_by(storefront_id=sf.id).order_by(Product.sort_order, Product.name).all()
    collections = {c.id: c.name for c in Collection.query.filter_by(storefront_id=sf.id).all()}
    return render_template("dashboard/products.html", products=products, collections=collections, sf=sf)


@app.route("/dashboard/products/new", methods=["GET", "POST"])
@login_required
@owner_required
def product_new():
    sf = current_user.storefront
    collections = Collection.query.filter_by(storefront_id=sf.id).order_by(Collection.sort_order).all()
    if request.method == "POST":
        return _save_product(sf, None)
    return render_template("dashboard/product_form.html", product=None, collections=collections, sf=sf)


@app.route("/dashboard/products/<int:product_id>/edit", methods=["GET", "POST"])
@login_required
@owner_required
def product_edit(product_id):
    sf = current_user.storefront
    product = Product.query.filter_by(id=product_id, storefront_id=sf.id).first_or_404()
    collections = Collection.query.filter_by(storefront_id=sf.id).order_by(Collection.sort_order).all()
    if request.method == "POST":
        return _save_product(sf, product)
    return render_template("dashboard/product_form.html", product=product, collections=collections, sf=sf)


def _save_product(sf, product):
    is_new = product is None
    if is_new:
        product = Product(storefront_id=sf.id)
        product.public_id = generate_public_id()

    name = request.form.get("name", "").strip()
    slug = request.form.get("slug", "").strip().lower()
    price = request.form.get("price", "").strip()
    old_price = request.form.get("old_price", "").strip()
    affiliate_url = request.form.get("affiliate_url", "").strip()
    cta_text = request.form.get("cta_text", "").strip() or "Beli Sekarang"
    collection_id = request.form.get("collection_id", "").strip()
    active = request.form.get("active") == "1"
    sort_order = request.form.get("sort_order", "0").strip()

    errors = []
    if not name:
        errors.append("Nama produk wajib diisi.")
    if not slug:
        slug = slugify(name)
    if not re.match(r"^[a-z0-9-]+$", slug):
        errors.append("Slug hanya boleh huruf kecil, angka, dan tanda hubung.")
    if not affiliate_url:
        errors.append("URL afiliasi wajib diisi.")
    elif not validate_affiliate_url(affiliate_url):
        errors.append("URL afiliasi tidak valid. Harus diawali http:// atau https://.")
    try:
        sort_order = int(sort_order)
    except ValueError:
        sort_order = 0

    if not errors:
        q = Product.query.filter_by(slug=slug, storefront_id=sf.id)
        if not is_new:
            q = q.filter(Product.id != product.id)
        if q.first():
            errors.append("Slug sudah digunakan untuk produk lain.")

    if errors:
        collections = Collection.query.filter_by(storefront_id=sf.id).order_by(Collection.sort_order).all()
        for e in errors:
            flash(e, "error")
        return render_template(
            "dashboard/product_form.html",
            product=product if not is_new else None,
            collections=collections,
            sf=sf,
            form_data=request.form,
        )

    collection_id = int(collection_id) if collection_id and collection_id.isdigit() else None
    if collection_id:
        coll = Collection.query.filter_by(id=collection_id, storefront_id=sf.id).first()
        if not coll:
            collection_id = None

    image = save_upload(request.files.get("image"))
    if image:
        if product.image_filename and os.path.exists(os.path.join(UPLOAD_DIR, product.image_filename)):
            try:
                os.remove(os.path.join(UPLOAD_DIR, product.image_filename))
            except OSError:
                pass
        product.image_filename = image

    product.name = name
    product.slug = slug
    product.price = price or None
    product.old_price = old_price or None
    product.affiliate_url = affiliate_url
    product.cta_text = cta_text
    product.collection_id = collection_id
    product.active = active
    product.sort_order = sort_order

    if is_new:
        db.session.add(product)
    db.session.commit()
    flash("Produk berhasil disimpan.", "success")
    return redirect(url_for("dashboard_products"))


@app.route("/dashboard/products/<int:product_id>/delete", methods=["POST"])
@login_required
@owner_required
def product_delete(product_id):
    sf = current_user.storefront
    product = Product.query.filter_by(id=product_id, storefront_id=sf.id).first_or_404()
    if product.image_filename and os.path.exists(os.path.join(UPLOAD_DIR, product.image_filename)):
        try:
            os.remove(os.path.join(UPLOAD_DIR, product.image_filename))
        except OSError:
            pass
    db.session.delete(product)
    db.session.commit()
    flash("Produk berhasil dihapus.", "success")
    return redirect(url_for("dashboard_products"))


@app.route("/dashboard/products/<int:product_id>/toggle", methods=["POST"])
@login_required
@owner_required
def product_toggle(product_id):
    sf = current_user.storefront
    product = Product.query.filter_by(id=product_id, storefront_id=sf.id).first_or_404()
    product.active = not product.active
    db.session.commit()
    flash("Status produk berhasil diubah.", "success")
    return redirect(url_for("dashboard_products"))


@app.route("/dashboard/products/<int:product_id>/move", methods=["POST"])
@login_required
@owner_required
def product_move(product_id):
    sf = current_user.storefront
    product = Product.query.filter_by(id=product_id, storefront_id=sf.id).first_or_404()
    direction = request.form.get("direction", "up")
    products = Product.query.filter_by(storefront_id=sf.id).order_by(Product.sort_order, Product.name).all()
    idx = None
    for i, p in enumerate(products):
        if p.id == product.id:
            idx = i
            break
    if idx is None:
        abort(404)
    if direction == "up" and idx > 0:
        products[idx].sort_order, products[idx - 1].sort_order = products[idx - 1].sort_order, products[idx].sort_order
    elif direction == "down" and idx < len(products) - 1:
        products[idx].sort_order, products[idx + 1].sort_order = products[idx + 1].sort_order, products[idx].sort_order
    db.session.commit()
    return redirect(url_for("dashboard_products"))


# ─── Collections ────────────────────────────────────────────────


@app.route("/dashboard/collections")
@login_required
@owner_required
def dashboard_collections():
    sf = current_user.storefront
    collections = Collection.query.filter_by(storefront_id=sf.id).order_by(Collection.sort_order).all()
    product_counts = {}
    for c in collections:
        product_counts[c.id] = Product.query.filter_by(collection_id=c.id, storefront_id=sf.id).count()
    return render_template("dashboard/collections.html", collections=collections, product_counts=product_counts, sf=sf)


@app.route("/dashboard/collections/new", methods=["GET", "POST"])
@login_required
@owner_required
def collection_new():
    sf = current_user.storefront
    if request.method == "POST":
        return _save_collection(sf, None)
    return render_template("dashboard/collection_form.html", collection=None, sf=sf)


@app.route("/dashboard/collections/<int:collection_id>/edit", methods=["GET", "POST"])
@login_required
@owner_required
def collection_edit(collection_id):
    sf = current_user.storefront
    coll = Collection.query.filter_by(id=collection_id, storefront_id=sf.id).first_or_404()
    if request.method == "POST":
        return _save_collection(sf, coll)
    return render_template("dashboard/collection_form.html", collection=coll, sf=sf)


def _save_collection(sf, coll):
    is_new = coll is None
    if is_new:
        coll = Collection(storefront_id=sf.id)

    name = request.form.get("name", "").strip()
    slug = request.form.get("slug", "").strip().lower()
    sort_order = request.form.get("sort_order", "0").strip()

    errors = []
    if not name:
        errors.append("Nama koleksi wajib diisi.")
    if not slug:
        slug = slugify(name)
    if not re.match(r"^[a-z0-9-]+$", slug):
        errors.append("Slug hanya boleh huruf kecil, angka, dan tanda hubung.")
    try:
        sort_order = int(sort_order)
    except ValueError:
        sort_order = 0

    if not errors:
        q = Collection.query.filter_by(slug=slug, storefront_id=sf.id)
        if not is_new:
            q = q.filter(Collection.id != coll.id)
        if q.first():
            errors.append("Slug sudah digunakan untuk koleksi lain.")

    if errors:
        for e in errors:
            flash(e, "error")
        return render_template("dashboard/collection_form.html", collection=coll if not is_new else None, sf=sf)

    coll.name = name
    coll.slug = slug
    coll.sort_order = sort_order

    if is_new:
        db.session.add(coll)
    db.session.commit()
    flash("Koleksi berhasil disimpan.", "success")
    return redirect(url_for("dashboard_collections"))


@app.route("/dashboard/collections/<int:collection_id>/delete", methods=["POST"])
@login_required
@owner_required
def collection_delete(collection_id):
    sf = current_user.storefront
    coll = Collection.query.filter_by(id=collection_id, storefront_id=sf.id).first_or_404()
    Product.query.filter_by(collection_id=coll.id, storefront_id=sf.id).update(
        {"collection_id": None}
    )
    db.session.delete(coll)
    db.session.commit()
    flash("Koleksi berhasil dihapus. Produk tetap aman.", "success")
    return redirect(url_for("dashboard_collections"))


@app.route("/dashboard/collections/<int:collection_id>/move", methods=["POST"])
@login_required
@owner_required
def collection_move(collection_id):
    sf = current_user.storefront
    coll = Collection.query.filter_by(id=collection_id, storefront_id=sf.id).first_or_404()
    direction = request.form.get("direction", "up")
    collections = Collection.query.filter_by(storefront_id=sf.id).order_by(Collection.sort_order, Collection.name).all()
    idx = None
    for i, c in enumerate(collections):
        if c.id == coll.id:
            idx = i
            break
    if idx is None:
        abort(404)
    if direction == "up" and idx > 0:
        collections[idx].sort_order, collections[idx - 1].sort_order = collections[idx - 1].sort_order, collections[idx].sort_order
    elif direction == "down" and idx < len(collections) - 1:
        collections[idx].sort_order, collections[idx + 1].sort_order = collections[idx + 1].sort_order, collections[idx].sort_order
    db.session.commit()
    return redirect(url_for("dashboard_collections"))


# ─── Analytics ──────────────────────────────────────────────────


@app.route("/dashboard/analytics")
@login_required
@owner_required
def dashboard_analytics():
    sf = current_user.storefront
    days = request.args.get("days", "30")
    try:
        days = int(days)
    except ValueError:
        days = 30
    days = min(max(days, 1), 90)
    data = get_analytics(sf, days)
    return render_template("dashboard/analytics.html", data=data, sf=sf, days=days)


# ─── Public Storefront ──────────────────────────────────────────


@app.route("/<username>")
def public_storefront(username):
    username = username.strip().lower()
    if username in RESERVED_USERNAMES:
        abort(404)
    sf = Storefront.query.filter_by(username=username).first()
    if not sf:
        abort(404)
    collections = Collection.query.filter_by(storefront_id=sf.id).order_by(Collection.sort_order).all()
    products = Product.query.filter_by(storefront_id=sf.id, active=True).order_by(Product.sort_order, Product.name).all()

    referrer = request.headers.get("Referer", "")
    device = classify_device(request.headers.get("User-Agent", ""))

    view = StoreView(storefront_id=sf.id, referrer=referrer, device=device)
    db.session.add(view)
    db.session.commit()

    return render_template(
        "storefront/index.html",
        storefront=sf,
        collections=collections,
        products=products,
    )


@app.route("/go/<public_id>")
def go(public_id):
    product = Product.query.filter_by(public_id=public_id, active=True).first_or_404()
    sf = product.storefront
    referrer = request.headers.get("Referer", "")
    device = classify_device(request.headers.get("User-Agent", ""))
    click = ProductClick(
        product_id=product.id,
        storefront_id=sf.id,
        referrer=referrer,
        device=device,
    )
    db.session.add(click)
    db.session.commit()
    return redirect(product.affiliate_url)


# ─── Error Handlers ─────────────────────────────────────────────


@app.errorhandler(404)
def not_found(e):
    return render_template("error.html", code=404, message="Halaman tidak ditemukan."), 404


@app.errorhandler(400)
def bad_request(e):
    description = e.description if hasattr(e, "description") else "Permintaan tidak valid."
    return render_template("error.html", code=400, message=description), 400


@app.errorhandler(401)
def unauthorized(e):
    flash("Silakan masuk terlebih dahulu.", "info")
    return redirect(url_for("login"))


@app.errorhandler(500)
def server_error(e):
    return render_template("error.html", code=500, message="Terjadi kesalahan server."), 500


# ─── Main ────────────────────────────────────────────────────────


def init_db():
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    db_path = os.path.join(BASE_DIR, "racunlink.db")
    if not os.path.exists(db_path):
        with app.app_context():
            db.create_all()
            print("✓ Database created: racunlink.db")
    else:
        with app.app_context():
            db.create_all()
            print("✓ Database ready.")


if __name__ == "__main__":
    init_db()
    app.run(debug=True, host="0.0.0.0", port=5000)