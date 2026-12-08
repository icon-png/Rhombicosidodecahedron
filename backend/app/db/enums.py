from enum import StrEnum


class UserRole(StrEnum):
    CUSTOMER = "customer"
    MANAGER = "manager"
    ADMIN = "admin"


class UniverseKind(StrEnum):
    GAME = "game"
    ANIME = "anime"
    MOVIE = "movie"
    OTHER = "other"


class ProductStatus(StrEnum):
    DRAFT = "draft"
    ACTIVE = "active"
    ARCHIVED = "archived"


class OrderStatus(StrEnum):
    CREATED = "created"
    PAID = "paid"
    PRINTING = "printing"
    SHIPPED = "shipped"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class CustomOrderStatus(StrEnum):
    NEW = "new"
    QUOTED = "quoted"
    APPROVED = "approved"
    IN_PRODUCTION = "in_production"
    COMPLETED = "completed"
    REJECTED = "rejected"
    CANCELLED = "cancelled"


class DeliveryMethod(StrEnum):
    PICKUP = "pickup"
    COURIER = "courier"


class PaymentMethod(StrEnum):
    MOCK_CARD = "mock_card"
    CASH = "cash"


class PaymentStatus(StrEnum):
    PENDING = "pending"
    SUCCEEDED = "succeeded"
    FAILED = "failed"
    REFUNDED = "refunded"


class FileKind(StrEnum):
    STL = "stl"
    OBJ = "obj"
    IMAGE = "image"
    OTHER = "other"
