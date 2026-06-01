"""
Server-side Pendo Track Event utility.

Sends track events to the Pendo Track API via HTTP POST.
"""
import json
import time
import logging
import urllib.request
import urllib.error

logger = logging.getLogger(__name__)

PENDO_DATA_HOST = "https://data.pendo.io"
PENDO_TRACK_EVENT_SECRET = "df1d8a38-754e-4840-8657-0707a903bf29"
PENDO_TRACK_ENDPOINT = f"{PENDO_DATA_HOST}/data/track"


def pendo_track(event: str, properties: dict = None, visitor_id: str = "system", account_id: str = "system") -> None:
    """
    Send a server-side track event to Pendo.

    Args:
        event: Descriptive event name.
        properties: Optional dict of event properties.
        visitor_id: Unique user identifier. Defaults to "system" for CLI usage.
        account_id: Unique account identifier. Defaults to "system" for CLI usage.
    """
    payload = {
        "type": "track",
        "event": event,
        "visitorId": visitor_id,
        "accountId": account_id,
        "timestamp": int(time.time() * 1000),
    }
    if properties:
        payload["properties"] = properties

    try:
        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            PENDO_TRACK_ENDPOINT,
            data=data,
            headers={
                "Content-Type": "application/json",
                "x-pendo-integration-key": PENDO_TRACK_EVENT_SECRET,
            },
            method="POST",
        )
        urllib.request.urlopen(req, timeout=5)
    except Exception as e:
        logger.debug("Pendo track event '%s' failed: %s", event, e)
