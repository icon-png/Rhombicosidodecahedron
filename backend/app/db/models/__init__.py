"""Import all ORM models so Alembic sees complete metadata."""

from app.db.models.cart import Cart, CartItem, Favorite
from app.db.models.catalog import (
    Category,
    Material,
    Product,
    ProductImage,
    ProductRating,
    ProductTag,
    ProductVariant,
    Size,
    Tag,
    Universe,
)
from app.db.models.custom_order import CustomOrder, CustomOrderFile
from app.db.models.order import Order, OrderItem, OrderStatusHistory, Payment
from app.db.models.review import Review
from app.db.models.user import User, UserAddress

__all__ = [
    "Cart",
    "CartItem",
    "Category",
    "CustomOrder",
    "CustomOrderFile",
    "Favorite",
    "Material",
    "Order",
    "OrderItem",
    "OrderStatusHistory",
    "Payment",
    "Product",
    "ProductImage",
    "ProductRating",
    "ProductTag",
    "ProductVariant",
    "Review",
    "Size",
    "Tag",
    "Universe",
    "User",
    "UserAddress",
]
