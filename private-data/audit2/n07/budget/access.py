import time
def query(provider, endpoint, data=None, timeout=40):
    import random; time.sleep(random.uniform(0.2, 1.2))
    return 200, {"choices": [{"message": {"content": "[100,0,0,0,0,0,0,0]"}, "finish_reason": "stop"}],
                 "usage": {"prompt_tokens": 100, "completion_tokens": 2000}, "model": "fake", "id": "x"}
