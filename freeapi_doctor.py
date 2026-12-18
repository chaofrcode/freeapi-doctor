#!/usr/bin/env python3
"""freeapi-doctor: check whether your free AI API keys are alive.

Zero dependencies, Python 3.9+ standard library only.
Keys are read from environment variables only, never printed in full,
never stored, and only sent to the provider's own official endpoint.

Usage:
    python3 freeapi_doctor.py            # check every provider with a key set
    python3 freeapi_doctor.py --list     # list providers and env vars
    python3 freeapi_doctor.py --demo     # fake data, no network, no keys
    python3 freeapi_doctor.py --json     # machine-readable output

Exit code: 0 = at least one key alive (or demo), 1 = keys set but all
failed, 2 = no keys found in the environment.
"""
import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.request

# Official endpoints only. Each check is a cheap read-only call
# (list models / verify token), never a paid generation request.
PROVIDERS = [
    {
        "name": "OpenRouter",
        "env": "OPENROUTER_API_KEY",
        "url": "https://openrouter.ai/api/v1/auth/key",
        "auth": "bearer",
        "note": "free models, ~50 req/day on free tier (check official page)",
    },
    {
        "name": "Groq",
        "env": "GROQ_API_KEY",
        "url": "https://api.groq.com/openai/v1/models",
        "auth": "bearer",
        "note": "free tier with rate limits per model",
    },
    {
        "name": "Cloudflare Workers AI",
        "env": "CLOUDFLARE_API_TOKEN",
        "url": "https://api.cloudflare.com/client/v4/user/tokens/verify",
        "auth": "bearer",
        "note": "10,000 Neurons/day free allocation",
    },
    {
        "name": "Google Gemini",
        "env": "GEMINI_API_KEY",
        "url": "https://generativelanguage.googleapis.com/v1beta/models",
        "auth": "query-key",
        "note": "free tier is small; Playground may ask for billing",
    },
    {
        "name": "SiliconFlow",
        "env": "SILICONFLOW_API_KEY",
        "url": "https://api.siliconflow.cn/v1/models",
        "auth": "bearer",
        "note": "some models free; check official pricing page",
    },
]

RATE_HEADERS = (
    "x-ratelimit-limit-requests",
    "x-ratelimit-remaining-requests",
    "x-ratelimit-limit-tokens",
    "x-ratelimit-remaining-tokens",
    "ratelimit-limit",
    "ratelimit-remaining",
    "retry-after",
)


def mask(key):
    """Show only enough to tell keys apart: first 3 + last 2 chars."""
    if not key:
        return "(none)"
    if len(key) <= 8:
        return "***"
    return key[:3] + "..." + key[-2:]


def classify(status):
    if status == 200:
        return "alive"
    if status in (401, 403):
        return "bad-key"
    if status == 429:
        return "rate-limited"
    if status and 500 <= status < 600:
        return "provider-error"
    return "error"


def check_provider(provider, key, timeout=10):
    url = provider["url"]
    headers = {"User-Agent": "freeapi-doctor/0.1"}
    if provider["auth"] == "bearer":
        headers["Authorization"] = "Bearer " + key
    elif provider["auth"] == "query-key":
        url = url + "?key=" + urllib.request.quote(key)
    req = urllib.request.Request(url, headers=headers)
    start = time.time()
    status, resp_headers, error = None, {}, None
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            status = resp.status
            resp_headers = {k.lower(): v for k, v in resp.headers.items()}
            resp.read(2048)
    except urllib.error.HTTPError as e:
        status = e.code
        resp_headers = {k.lower(): v for k, v in e.headers.items()} if e.headers else {}
    except Exception as e:  # network, DNS, timeout
        error = type(e).__name__
    ms = int((time.time() - start) * 1000)
    limits = {h: resp_headers[h] for h in RATE_HEADERS if h in resp_headers}
    return {
        "provider": provider["name"],
        "env": provider["env"],
        "key": mask(key),
        "status": status,
        "state": classify(status) if status else "unreachable",
        "ms": ms,
        "limits": limits,
        "error": error,
    }


DEMO = [
    {"provider": "OpenRouter", "env": "OPENROUTER_API_KEY", "key": "sk-...a1",
     "status": 200, "state": "alive", "ms": 412,
     "limits": {"x-ratelimit-remaining-requests": "37"}, "error": None},
    {"provider": "Groq", "env": "GROQ_API_KEY", "key": "gsk...9z",
     "status": 429, "state": "rate-limited", "ms": 268,
     "limits": {"retry-after": "42"}, "error": None},
    {"provider": "Cloudflare Workers AI", "env": "CLOUDFLARE_API_TOKEN",
     "key": "cf_...Q7", "status": 200, "state": "alive", "ms": 531,
     "limits": {}, "error": None},
    {"provider": "Google Gemini", "env": "GEMINI_API_KEY", "key": "AIz...k2",
     "status": 403, "state": "bad-key", "ms": 390, "limits": {}, "error": None},
]

ICONS = {"alive": "OK  ", "rate-limited": "WAIT", "bad-key": "BAD ",
         "provider-error": "DOWN", "unreachable": "FAIL", "error": "ERR "}


def render(results, demo=False):
    lines = []
    if demo:
        lines.append("DEMO MODE - fake data, no network, no real keys")
    for r in results:
        extra = ""
        if r["limits"]:
            extra = "  " + " ".join("%s=%s" % kv for kv in r["limits"].items())
        if r["error"]:
            extra += "  " + r["error"]
        lines.append("[%s] %-24s key %s  HTTP %s  %dms%s" % (
            ICONS.get(r["state"], "?   "), r["provider"], r["key"],
            r["status"] or "-", r["ms"], extra))
    alive = sum(1 for r in results if r["state"] == "alive")
    lines.append("")
    lines.append("%d/%d keys alive" % (alive, len(results)))
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Check free AI API keys are alive.")
    ap.add_argument("--list", action="store_true", help="list providers and env vars")
    ap.add_argument("--demo", action="store_true", help="fake data, no network")
    ap.add_argument("--json", action="store_true", help="machine-readable output")
    ap.add_argument("--timeout", type=float, default=10)
    args = ap.parse_args(argv)

    if args.list:
        for p in PROVIDERS:
            print("%-24s %-24s %s" % (p["name"], p["env"], p["note"]))
        return 0

    if args.demo:
        results = DEMO
        print(json.dumps(results, indent=2) if args.json else render(results, demo=True))
        return 0

    results = []
    for p in PROVIDERS:
        key = os.environ.get(p["env"], "").strip()
        if key:
            results.append(check_provider(p, key, timeout=args.timeout))

    if not results:
        print("No keys found. Set one of: " +
              ", ".join(p["env"] for p in PROVIDERS))
        print("Or try: python3 freeapi_doctor.py --demo")
        return 2

    print(json.dumps(results, indent=2) if args.json else render(results))
    return 0 if any(r["state"] == "alive" for r in results) else 1


if __name__ == "__main__":
    sys.exit(main())
