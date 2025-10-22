from src.aggregate.app import handler

def test_aggregate_no_records():
    res = handler({"Records": []}, None)
    assert res["processed"] == 0
