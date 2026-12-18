import sys, json, time, statistics
sys.path.insert(0, sys.argv[1])
import frontier, access
from study_cases import stamp
frontier.CEILING_USD = 100
gaps = []
orig_exists = frontier.Path.exists
last_check = {}
real_reserve = frontier.reserve
def timed_reserve(label, amount, settle=False):
    if not settle:
        gaps.append(time.perf_counter() - last_check["t"])
    return real_reserve(label, amount, settle)
frontier.reserve = timed_reserve
class P(type(frontier.ROOT)):
    pass
real_root = frontier.ROOT
import pathlib
orig = pathlib.Path.exists
def exists(self):
    if self.name == "STOP" and threading_main():
        last_check["t"] = time.perf_counter()
    return orig(self)
import threading
threading_main = lambda: threading.current_thread() is threading.main_thread()
pathlib.Path.exists = exists
texts = [f"prompt {i}" for i in range(15)]
jobs = dict(sorted({stamp(t): (t, tuple(range(8))) for t in texts}.items()))
frontier.evaluate("astra", "pairs", jobs, 0)
print("window from STOP check to reservation, ms: median %.2f max %.2f n %d" % (statistics.median(gaps)*1e3, max(gaps)*1e3, len(gaps)))
