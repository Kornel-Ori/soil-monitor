from schemas import ReadingCreate


def test_reading_create():
    reading = ReadingCreate(
        moisture_percent=35.5,
        node_id=1
    )

    assert reading.moisture_percent == 35.5
    assert reading.node_id == 1


def test_reading_create_dump():
    reading = ReadingCreate(
        moisture_percent=40.0,
        node_id=1
    )

    assert reading.model_dump() == {
        "moisture_percent": 40.0,
        "node_id": 1
    }
