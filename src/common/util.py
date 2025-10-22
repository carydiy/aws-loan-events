from __future__ import annotations
import json
import logging
from datetime import datetime
from typing import Any, Dict, Tuple

LOG = logging.getLogger(__name__)

def setup_logging(level: str = "INFO") -> None:
    LOG.setLevel(level.upper())

def parse_iso8601(ts: str) -> datetime:
    # Accept 'Z' suffix
    if ts.endswith("Z"):
        ts = ts[:-1] + "+00:00"
    return datetime.fromisoformat(ts)

def json_response(code: int, body: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "statusCode": code,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps(body, separators=(",", ":")),
    }

def validate_event(evt: Dict[str, Any]) -> Tuple[bool, str]:
    required = ["loan_id", "event", "amount", "ts", "state"]
    for k in required:
        if k not in evt:
            return False, f"Missing field: {k}"
    if not isinstance(evt["loan_id"], str):
        return False, "loan_id must be string"
    if not isinstance(evt["event"], str):
        return False, "event must be string"
    try:
        float(evt["amount"])
    except Exception:
        return False, "amount must be number"
    try:
        parse_iso8601(evt["ts"])
    except Exception:
        return False, "ts must be RFC3339/ISO-8601"
    if not isinstance(evt["state"], str) or len(evt["state"]) not in (2, 3):
        return False, "state must be 2-3 char code"
    return True, ""
