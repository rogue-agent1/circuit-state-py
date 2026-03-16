#!/usr/bin/env python3
"""Advanced circuit breaker with half-open state and metrics."""
import time, sys

class CircuitBreaker:
    CLOSED, OPEN, HALF_OPEN = "closed", "open", "half_open"
    def __init__(self, threshold=3, timeout=5, success_threshold=2):
        self.state = self.CLOSED; self.failures = 0; self.successes = 0
        self.threshold = threshold; self.timeout = timeout
        self.success_threshold = success_threshold; self.last_failure = 0
        self.metrics = {"total": 0, "success": 0, "failure": 0, "rejected": 0}
    def call(self, fn, *args):
        if self.state == self.OPEN:
            if time.time() - self.last_failure > self.timeout:
                self.state = self.HALF_OPEN; self.successes = 0
            else:
                self.metrics["rejected"] += 1; raise RuntimeError("Circuit OPEN")
        self.metrics["total"] += 1
        try:
            result = fn(*args); self._on_success(); return result
        except Exception as e: self._on_failure(); raise
    def _on_success(self):
        self.metrics["success"] += 1
        if self.state == self.HALF_OPEN:
            self.successes += 1
            if self.successes >= self.success_threshold:
                self.state = self.CLOSED; self.failures = 0
        else: self.failures = 0
    def _on_failure(self):
        self.metrics["failure"] += 1; self.failures += 1; self.last_failure = time.time()
        if self.failures >= self.threshold: self.state = self.OPEN

if __name__ == "__main__":
    cb = CircuitBreaker(threshold=2, timeout=0.1)
    call_count = [0]
    def flaky():
        call_count[0] += 1
        if call_count[0] <= 3: raise ValueError("fail")
        return "ok"
    for i in range(6):
        try: r = cb.call(flaky); print(f"Call {i}: {r} [{cb.state}]")
        except Exception as e: print(f"Call {i}: {e} [{cb.state}]")
        if cb.state == "open": time.sleep(0.15)
    print(f"Metrics: {cb.metrics}")
