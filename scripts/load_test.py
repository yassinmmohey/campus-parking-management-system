"""NFR1 local HTTP benchmark. Uses only the standard library."""

import argparse
import json
import math
import os
import re
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from http.cookiejar import CookieJar
from time import perf_counter, sleep
from urllib.error import URLError
from urllib.parse import urlencode
from urllib.request import HTTPCookieProcessor, Request, build_opener
from zoneinfo import ZoneInfo

URL = "http://127.0.0.1:5000"


def login(uid: str, password: str) -> Callable:
    """Create a separate signed-in browser session outside the measured interval."""
    client = build_opener(HTTPCookieProcessor(CookieJar()))
    with client.open(URL + "/login", timeout=30) as response:
        token = re.search(r'name="csrf" value="([^"]+)"', response.read().decode())[1]
    data = urlencode(
        {"university_id": uid, "password": password, "csrf": token}
    ).encode()
    with client.open(URL + "/login", data, timeout=30) as response:
        if response.url != URL + "/" or b"Sign out" not in response.read():
            raise RuntimeError("Login failed. Check the seed and benchmark mode.")
    return client.open


def gate() -> None:
    """Check the decision contract. Unknown demo credentials must still be logged."""
    time = datetime.now(ZoneInfo("Africa/Cairo")).replace(tzinfo=None).isoformat()
    payload = {
        "plate": "BENCH",
        "credential_id": "BENCH",
        "gate_id": "G1",
        "time": time,
    }
    headers = {
        "Content-Type": "application/json",
        "X-Gate-Key": os.getenv("GATE_API_KEY", "campus-demo-2026"),
    }
    with build_opener().open(
        Request(URL + "/api/gate/check", json.dumps(payload).encode(), headers),
        timeout=10,
    ) as response:
        if json.load(response)["reason"] != "ID and plate do not match":
            raise ValueError("Unexpected decision")


def measure(action: Callable) -> float:
    """Include network and queueing latency. Failures miss the target."""
    start = perf_counter()
    try:
        action()
    except (URLError, TimeoutError, ValueError, OSError):
        return math.inf
    return perf_counter() - start


def run(distinct: bool, cycles: int) -> None:
    """Stagger 100 sessions and ten checks per second concurrently."""
    with ThreadPoolExecutor(max_workers=4) as pool:
        clients = list(
            pool.map(
                lambda i: (
                    login(f"L{i:04}", "Bench#2026a")
                    if distinct
                    else login("S100", "Student#2026a")
                ),
                range(100),
            )
        )

    def page(i: int) -> None:
        """Require authenticated HTML, not a redirect to sign-in."""
        with clients[i](URL + "/spaces", timeout=10) as response:
            if b"Sign out" not in response.read():
                raise ValueError("Unexpected page")

    print(
        f"100 {'distinct accounts' if distinct else 'independent sessions'} · {cycles} x 10 seconds"
    )
    results = {"Pages": [], "Gate checks": []}
    with ThreadPoolExecutor(max_workers=32) as pool:
        start = perf_counter()
        for n in range(100 * cycles):
            sleep(max(0, start + n / 10 - perf_counter()))
            results["Pages"].append(pool.submit(measure, lambda i=n % 100: page(i)))
            results["Gate checks"].append(pool.submit(measure, gate))
    passed = True
    for name, futures in results.items():
        times = sorted(f.result() for f in futures)
        share = sum(t < 2 for t in times) * 100 / len(times)
        print(
            f"{name} · {len(times)} requests · {share:.1f}% under 2 s · p95 {times[math.ceil(0.95 * len(times)) - 1]:.3f} s · {times.count(math.inf)} errors"
        )
        passed = passed and share >= 95
    if not passed:
        raise SystemExit(1)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--distinct", action="store_true", help="Use a fresh --load fixture."
    )
    parser.add_argument("--cycles", type=int, default=2)
    args = parser.parse_args()
    run(args.distinct, max(1, args.cycles))
