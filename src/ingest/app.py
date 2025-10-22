from __future__ import annotations
import os
import json
import logging
import boto3
from typing import Any, Dict
from common.util import setup_logging, json_response, validate_event

setup_logging(os.getenv("LOG_LEVEL", "INFO"))
LOG = logging.getLogger(__name__)
dynamodb = boto3.resource("dynamodb")
TABLE = dynamodb.Table(os.environ["TABLE_NAME"])

def handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    try:
        body = event.get("body") or "{}"
        if isinstance(body, str):
            payload = json.loads(body)
        else:
            payload = body

        ok, msg = validate_event(payload)
        if not ok:
            LOG.warning("validation_error: %s", msg)
            return json_response(400, {"error": msg})

        item = {
            "loan_id": payload["loan_id"],
            "ts": payload["ts"],
            "event": payload["event"],
            "amount": float(payload["amount"]),
            "state": payload["state"].upper(),
        }
        TABLE.put_item(Item=item)
        LOG.info("event_ingested %s", json.dumps(item))
        return json_response(200, {"ok": True})
    except Exception as e:
        LOG.exception("ingest_error")
        return json_response(500, {"error": str(e)})
