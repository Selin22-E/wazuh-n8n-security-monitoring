#!/usr/bin/env python3
import json
import sys
import requests

try:
    alert_file_path = sys.argv[1]
    hook_url = sys.argv[3]
except IndexError:
    sys.exit(1)

try:
    with open(alert_file_path, "r") as f:
        alert_data = json.load(f)
    response = requests.post(
        hook_url,
        json=alert_data,
        headers={"Content-Type": "application/json"},
        timeout=2,
    )
except Exception:
    sys.exit(1)

sys.exit(0)
