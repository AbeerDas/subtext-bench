"""Stand-in for the provider call. No network."""
import time, json
def query(provider, endpoint, data=None, timeout=40):
    time.sleep(1.5)
    return 200, {"choices": [{"message": {"content": "[100,0,0,0,0,0,0,0]"}, "finish_reason": "stop"}],
                 "usage": {"prompt_tokens": 100, "completion_tokens": 2000}, "model": "fake", "id": "x"}
