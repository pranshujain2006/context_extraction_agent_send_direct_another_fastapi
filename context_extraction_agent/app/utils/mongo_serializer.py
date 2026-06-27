from datetime import date, datetime
from decimal import Decimal
from typing import Any

from bson import ObjectId
from bson.decimal128 import Decimal128


def serialize_mongo_data(value: Any) -> Any:
    """
    MongoDB specific values ko JSON-safe values me convert karta hai.
    ObjectId -> str
    datetime/date -> isoformat string
    Decimal128/Decimal -> str
    dict/list/tuple -> recursive conversion
    """

    if isinstance(value, ObjectId):
        return str(value)

    if isinstance(value, (datetime, date)):
        return value.isoformat()

    if isinstance(value, Decimal128):
        return str(value.to_decimal())

    if isinstance(value, Decimal):
        return str(value)

    if isinstance(value, bytes):
        return value.decode("utf-8", errors="replace")

    if isinstance(value, dict):
        return {str(key): serialize_mongo_data(item) for key, item in value.items()}

    if isinstance(value, (list, tuple, set)):
        return [serialize_mongo_data(item) for item in value]

    return value


def normalize_mongo_filter(value: Any, key: str = "") -> Any:
    """
    Request JSON se aane wale _id string ko ObjectId me convert karta hai.
    Example:
    {"_id": "64f..."} -> {"_id": ObjectId("64f...")}
    """

    if isinstance(value, dict):
        return {
            item_key: normalize_mongo_filter(item_value, item_key)
            for item_key, item_value in value.items()
        }

    if isinstance(value, list):
        return [normalize_mongo_filter(item, key) for item in value]

    if key == "_id" and isinstance(value, str) and ObjectId.is_valid(value):
        return ObjectId(value)

    return value
