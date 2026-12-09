"""Compare two opening lines for the same product via Pluck's public API."""

import argparse
from datetime import datetime, timezone
import json
import math
from pathlib import Path
import sys
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


ORIGIN = "https://plucklive.com"
DEFAULT_HOOKS = [
    "Watch the paper towel under this travel mug when I tip it over.",
    "This travel mug comes in three colors.",
]


def call(path, hook, product, expected):
    url = ORIGIN + path + "?" + urlencode({"hook": hook, "product": product})
    req = Request(url, headers={"Accept": "application/json", "User-Agent": "hook-comparison/1.0"})
    try:
        response = urlopen(req, timeout=25)
    except HTTPError as error:
        if error.code != expected:
            raise RuntimeError(f"{path} returned HTTP {error.code}") from error
        response = error
    with response:
        if response.status != expected:
            raise RuntimeError(f"{path} returned HTTP {response.status}, expected {expected}")
        return json.load(response)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--product", default="travel mug")
    parser.add_argument("--hooks", nargs=2, metavar=("OPENING_A", "OPENING_B"), default=DEFAULT_HOOKS)
    parser.add_argument("--save", type=Path, help="Write the live preview responses and quote")
    args = parser.parse_args()
    if not all(value.strip() for value in [args.product, *args.hooks]):
        parser.error("Supply a product and two nonempty hooks.")

    results = []
    for hook in args.hooks:
        preview = call("/api/v1/score-hook", hook, args.product, 200)
        score = preview.get("score")
        if type(score) not in (int, float) or not math.isfinite(score) or not 0 <= score <= 3:
            raise ValueError("Preview score is outside the documented 0 to 3 scale")
        results.append({"hook": hook, "preview": preview})

    quote = call("/api/x402/score-hook", args.hooks[0], args.product, 402)
    if not isinstance(quote.get("accepts"), list) or not quote["accepts"]:
        raise ValueError("No payment option was returned with the quote")
    for index, result in enumerate(results):
        preview = result["preview"]
        print(f'{chr(65 + index)} | {preview["score"]:.2f}/3 | {preview.get("verdict", "unrated")} | {result["hook"]}')
    a, b = (row["preview"]["score"] for row in results)
    lead = "tie" if a == b else ("A" if a > b else "B")
    print(f"Preview lead: {lead} | Paid endpoint: HTTP 402 | Payments sent: 0")
    if args.save:
        capture = {"capturedUtc": datetime.now(timezone.utc).isoformat(),
                   "product": args.product, "results": results, "quote": quote}
        args.save.write_text(json.dumps(capture, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    try:
        main()
    except (URLError, TimeoutError, ValueError, RuntimeError, OSError) as error:
        sys.exit(f"Comparison failed: {error}")
