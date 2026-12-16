from asyncio import TimeoutError, run, sleep, wait_for
from time import perf_counter


async def fake_api(case, attempt):
    await sleep(10 if case == "slow" else 1)
    if case == "flaky" and attempt == 1:
        return 503
    return 200


async def generate(case, improved):
    started = perf_counter()
    attempts = 0
    trace = []
    for attempt in range(1, 3 if improved else 2):
        attempts = attempt
        call_started = perf_counter()
        try:
            status = await wait_for(fake_api(case, attempt), timeout=5 if improved else None)
        except TimeoutError:
            status = "timeout"
        trace.append({"attempt": attempt, "response": status,
                      "seconds": round(perf_counter() - call_started, 2)})
        if status != 503:
            break

    outcome = {200: "completed", 503: "failed", "timeout": "timeout"}[status]
    return {"status": outcome, "calls": attempts,
            "workerSeconds": round(perf_counter() - started, 2), "trace": trace}


async def main():
    expected = {"normal": ("completed", 1, 2),
                "slow": ("timeout", 1, 6),
                "flaky": ("completed", 2, 3)}
    for case, (status, calls, limit) in expected.items():
        before = await generate(case, improved=False)
        after = await generate(case, improved=True)
        passed = after["status"] == status and after["calls"] == calls and after["workerSeconds"] <= limit
        print(case, "PASS" if passed else "FAIL", flush=True)
        print("  before", before, flush=True)
        print("  after ", after, flush=True)
        if not passed:
            raise SystemExit(1)


if __name__ == "__main__":
    run(main())
