from __future__ import annotations
import os
import json
import logging
from datetime import datetime, timezone
from typing import Any, Dict, List, Tuple

import boto3

from common.util import setup_logging

setup_logging(os.getenv("LOG_LEVEL", "INFO"))
LOG = logging.getLogger(__name__)

dynamodb = boto3.resource("dynamodb")
metrics_table = dynamodb.Table(os.environ["METRICS_TABLE_NAME"])
sns = boto3.client("sns")
ALERT_TOPIC_ARN = os.environ["ALERT_TOPIC_ARN"]

def _ymd(ts: str) -> str:
    # '2025-10-22T15:00:33Z' -> '2025-10-22'
    if ts.endswith("Z"):
        ts = ts[:-1] + "+00:00"
    dt = datetime.fromisoformat(ts)
    return dt.date().isoformat()

def _state_event(state: str, event: str) -> str:
    return f"{state.upper()}#{event}"

def _maybe_alert(state: str, event: str, amount: float, loan_id: str) -> None:
    # Example heuristic: alert on unusually large payments
    if event == "payment" and amount >= 10000:
        msg = json.dumps({"loan_id": loan_id, "state": state, "event": event, "amount": amount})
        LOG.info("publishing_alert %s", msg)
        sns.publish(TopicArn=ALERT_TOPIC_ARN, Message=msg, Subject="Large payment detected")

def handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    # DynamoDB Stream batch
    processed = 0
    for record in event.get("Records", []):
        if record.get("eventName") not in ("INSERT", "MODIFY"):
            continue
        newimg = record.get("dynamodb", {}).get("NewImage", {})
        if not newimg:
            continue

        loan_id = newimg["loan_id"]["S"]
        ts = newimg["ts"]["S"]
        evt = newimg["event"]["S"]
        amount = float(newimg["amount"]["N"])
        state = newimg["state"]["S"]

        date = _ymd(ts)
        se = _state_event(state, evt)

        # Increment daily counter
        metrics_table.update_item(
            Key={"date": date, "state_event": se},
            UpdateExpression="ADD #c :one",
            ExpressionAttributeNames={"#c": "count"},
            ExpressionAttributeValues={":one": 1},
        )

        _maybe_alert(state, evt, amount, loan_id)
        processed += 1

    return {"processed": processed}
