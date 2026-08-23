import secrets
from datetime import datetime

from flask_login import UserMixin
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import check_password_hash, generate_password_hash

db = SQLAlchemy()


def _now():
    return datetime.utcnow()


def generate_public_id():
    return secrets.token_urlsafe(10)


class User(UserMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(255), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=_now)

    storefront = db.relationship(
        "Storefront", back_populates="user", uselist=False, cascade="all, delete-orphan"
    )

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class Storefront(db.Model):
    __tablename__ = "storefronts"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id"), nullable=False, unique=True
    )
    username = db.Column(db.String(30), unique=True, index=True)
    display_name = db.Column(db.String(80))
    bio = db.Column(db.String(300))
    primary_category = db.Column(db.String(80))
    created_at = db.Column(db.DateTime, default=_now)

    user = db.relationship("User", back_populates="storefront")
    collections = db.relationship(
        "Collection",
        back_populates="storefront",
        cascade="all, delete-orphan",
        order_by="Collection.sort_order",
    )
    products = db.relationship(
        "Product",
        back_populates="storefront",
        cascade="all, delete-orphan",
        order_by="Product.sort_order",
    )
    views = db.relationship(
        "StoreView", back_populates="storefront", cascade="all, delete-orphan"
    )


class Collection(db.Model):
    __tablename__ = "collections"

    id = db.Column(db.Integer, primary_key=True)
    storefront_id = db.Column(
        db.Integer,
        db.ForeignKey("storefronts.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    name = db.Column(db.String(80), nullable=False)
    slug = db.Column(db.String(80), nullable=False)
    sort_order = db.Column(db.Integer, default=0)

    storefront = db.relationship("Storefront", back_populates="collections")
    products = db.relationship("Product", back_populates="collection")


class Product(db.Model):
    __tablename__ = "products"

    id = db.Column(db.Integer, primary_key=True)
    storefront_id = db.Column(
        db.Integer,
        db.ForeignKey("storefronts.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    collection_id = db.Column(
        db.Integer,
        db.ForeignKey("collections.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    public_id = db.Column(db.String(40), unique=True, nullable=False, default=generate_public_id)

    name = db.Column(db.String(160), nullable=False)
    slug = db.Column(db.String(180), nullable=False)
    price = db.Column(db.String(60))
    old_price = db.Column(db.String(60))
    affiliate_url = db.Column(db.Text, nullable=False)
    cta_text = db.Column(db.String(60), default="Beli Sekarang")
    image_filename = db.Column(db.String(120))
    active = db.Column(db.Boolean, default=True, nullable=False)
    sort_order = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=_now)
    updated_at = db.Column(db.DateTime, default=_now, onupdate=_now)

    storefront = db.relationship("Storefront", back_populates="products")
    collection = db.relationship("Collection", back_populates="products")
    clicks = db.relationship(
        "ProductClick", back_populates="product", cascade="all, delete-orphan"
    )


class StoreView(db.Model):
    __tablename__ = "store_views"

    id = db.Column(db.Integer, primary_key=True)
    storefront_id = db.Column(
        db.Integer,
        db.ForeignKey("storefronts.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    referrer = db.Column(db.String(500))
    device = db.Column(db.String(20))
    created_at = db.Column(db.DateTime, default=_now, index=True)

    storefront = db.relationship("Storefront", back_populates="views")


class ProductClick(db.Model):
    __tablename__ = "product_clicks"

    id = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(
        db.Integer,
        db.ForeignKey("products.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    storefront_id = db.Column(
        db.Integer,
        db.ForeignKey("storefronts.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    referrer = db.Column(db.String(500))
    device = db.Column(db.String(20))
    created_at = db.Column(db.DateTime, default=_now, index=True)

    product = db.relationship("Product", back_populates="clicks")
    storefront = db.relationship("Storefront")
