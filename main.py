import hashlib
import hmac
import json
import os
import sys
from datetime import datetime, timezone

import requests

ENDPOINT_URL = os.environ.get("ENDPOINT_URL", "")
def build_payload(action_run_link):
    return {
        "action_run_link": action_run_link,
        "email": "reuben.gorda@gmail.com",
        "name": "Reuben Mark Gorda",
        "repository_link": "https://github.com/mambo001/b12-full-stack",
        "resume_link": "https://drive.google.com/file/d/1k5eFoF7GWgvJaxlrsILy89UTo9iPe1Tu/view?usp=drive_link",
        "timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z",
    }

def sign_payload(body, signing_secret):
    digest = hmac.new(
        signing_secret.encode("utf-8"),
        body,
        hashlib.sha256,
    ).hexdigest()
    return f"sha256={digest}"

def canonicalize(payload):
    return json.dumps(payload, separators=(",", ":"), sort_keys=True).encode("utf-8")

def submit(action_run_link, signing_secret):
    payload = build_payload(action_run_link)
    body = canonicalize(payload)
    signature = sign_payload(body, signing_secret)

    print(f"Submitting to {ENDPOINT_URL}...")
    print(f"Payload: {body.decode('utf-8')}")
    print(f"Signature: {signature}")

    response = requests.post(
        ENDPOINT_URL,
        data=body,
        headers={
            "Content-Type": "application/json",
            "X-Signature-256": signature,
        },
    )

    print(f"Status: {response.status_code}")
    print(f"Response: {response.text}")

    if response.status_code != 200:
        print("Submission failed.")
        sys.exit(1)

    data = response.json()
    if data.get("success"):
        print(f"\nReceipt: {data['receipt']}")
    else:
        print(f"Unexpected response. error: {data}")
        sys.exit(1)

if __name__ == "__main__":
    action_run_link = os.environ.get("ACTION_RUN_LINK", "")
    signing_secret = os.environ.get("B12_SIGNING_SECRET", "")

    if not action_run_link:
        print("ACTION_RUN_LINK environment variable is required.")
        sys.exit(1)

    if not signing_secret:
        print("B12_SIGNING_SECRET environment variable is required.")
        sys.exit(1)

    submit(action_run_link, signing_secret)
