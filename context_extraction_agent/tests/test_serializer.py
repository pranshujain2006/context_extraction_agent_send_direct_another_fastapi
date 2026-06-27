from datetime import datetime

from bson import ObjectId

from app.utils.mongo_serializer import normalize_mongo_filter, serialize_mongo_data


def test_object_id_serialization():
    object_id = ObjectId()
    data = {"_id": object_id, "name": "test"}

    result = serialize_mongo_data(data)

    assert result["_id"] == str(object_id)
    assert result["name"] == "test"


def test_datetime_serialization():
    now = datetime(2026, 1, 1, 10, 30, 0)
    data = {"createdAt": now}

    result = serialize_mongo_data(data)

    assert result["createdAt"] == "2026-01-01T10:30:00"


def test_nested_serialization():
    object_id = ObjectId()
    data = {
        "_id": object_id,
        "items": [
            {
                "child_id": object_id,
                "value": 10,
            }
        ],
    }

    result = serialize_mongo_data(data)

    assert result["_id"] == str(object_id)
    assert result["items"][0]["child_id"] == str(object_id)


def test_normalize_mongo_filter_for_id():
    object_id = ObjectId()
    data = {"_id": str(object_id)}

    result = normalize_mongo_filter(data)

    assert result["_id"] == object_id
