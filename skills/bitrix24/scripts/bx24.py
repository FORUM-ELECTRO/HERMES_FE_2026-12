#!/usr/bin/env python3
"""Call Bitrix24 REST methods through an incoming webhook."""

import argparse
import json
import os
import sys
import urllib.error
import urllib.request

DEFAULT_ENV = "BX24_WEBHOOK_URL"
TIMEOUT_SECONDS = 30


def build_request(method: str, params: dict, webhook: str) -> urllib.request.Request:
    endpoint = f"{webhook.rstrip('/')}/{method.strip('/')}.json"
    body = json.dumps(params, ensure_ascii=False).encode("utf-8")
    return urllib.request.Request(
        endpoint,
        data=body,
        headers={"Content-Type": "application/json", "Accept": "application/json"},
        method="POST",
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Call a Bitrix24 REST method via incoming webhook")
    parser.add_argument("method", help="REST method, e.g. profile or crm.deal.list")
    parser.add_argument("params", nargs="?", default="{}", help="JSON object of parameters, or - for stdin")
    parser.add_argument("--webhook-env", default=DEFAULT_ENV, help=f"Environment variable with webhook URL (default: {DEFAULT_ENV})")
    parser.add_argument("--pretty", action="store_true", help="Pretty-print JSON output")
    args = parser.parse_args()

    webhook = os.environ.get(args.webhook_env)
    if not webhook:
        print(f"error: environment variable {args.webhook_env} is not set", file=sys.stderr)
        return 2

    raw_params = sys.stdin.read() if args.params == "-" else args.params
    try:
        params = json.loads(raw_params) if raw_params.strip() else {}
    except json.JSONDecodeError as exc:
        print(f"error: invalid JSON parameters: {exc}", file=sys.stderr)
        return 2
    if not isinstance(params, dict):
        print("error: parameters must be a JSON object", file=sys.stderr)
        return 2

    req = build_request(args.method, params, webhook)
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT_SECONDS) as resp:
            body = resp.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", "replace")
        print(f"HTTP {exc.code}: {body[:2000]}", file=sys.stderr)
        return 1
    except urllib.error.URLError as exc:
        print(f"connection error: {exc.reason}", file=sys.stderr)
        return 1

    try:
        parsed = json.loads(body)
    except json.JSONDecodeError:
        print(body)
        return 0

    if isinstance(parsed, dict) and parsed.get("error"):
        print(json.dumps(parsed, ensure_ascii=False, indent=2 if args.pretty else None), file=sys.stderr)
        return 1

    print(json.dumps(parsed, ensure_ascii=False, indent=2 if args.pretty else None))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
