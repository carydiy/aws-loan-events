import json
from src.ingest.app import handler

def test_ingest_validation_error(monkeypatch):
    # Missing fields
    evt = {"body": json.dumps({"loan_id":"x"})}
    res = handler(evt, None)
    assert res["statusCode"] == 400

def test_ingest_ok(monkeypatch):
    class TableMock:
        def put_item(self, Item): return None
    class DynamoMock:
        def Table(self, name): return TableMock()

    monkeypatch.setenv("TABLE_NAME", "tbl")
    monkeypatch.setenv("LOG_LEVEL", "ERROR")
    import src.ingest.app as ingest
    ingest.dynamodb = DynamoMock()  # patch resource

    body = {"loan_id":"L1","event":"payment","amount":5,"ts":"2025-10-22T00:00:00Z","state":"VA"}
    res = ingest.handler({"body": json.dumps(body)}, None)
    assert res["statusCode"] == 200
