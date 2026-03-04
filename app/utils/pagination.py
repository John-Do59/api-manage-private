from typing import TypeVar, List, Generic, Type, Any
from math import ceil
from app.schemas.pagination import PaginatedResponse

T = TypeVar("T")

def get_pagination_params(page: int, size: int) -> tuple[int, int]:
    """Calculates skip and limit for SQLAlchemy queries."""
    if page < 1:
        page = 1
    if size < 1:
        size = 10
    skip = (page - 1) * size
    return skip, size

def to_paginated_response(
    items: List[Any],
    total: int,
    page: int,
    size: int
) -> dict:
    """Creates a standard paginated response dictionary."""
    pages = ceil(total / size) if size > 0 else 0
    return {
        "items": items,
        "total": total,
        "page": page,
        "size": size,
        "pages": pages
    }
