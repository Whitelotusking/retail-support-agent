import json
import os
import time
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


class ModelUnavailable(RuntimeError):
    pass


class Ollama:
    def __init__(self, url=None, model=None):
        self.url = (url or os.getenv("OLLAMA_HOST") or "http://127.0.0.1:11434").rstrip("/")
        if "://" not in self.url:
            self.url = "http://" + self.url
        self.model = model or os.getenv("OLLAMA_MODEL") or "qwen3:1.7b"

    def chat(self, messages, tools=None):
        body = dict(model=self.model, messages=messages, stream=False, think=False,
                    options=dict(temperature=0, num_ctx=4096))
        cpu_threads = os.getenv("RETAIL_CPU_THREADS")
        if cpu_threads:
            body["options"].update(num_gpu=0, num_thread=max(1, int(cpu_threads)))
            body["keep_alive"] = "30s"
        if tools:
            body["tools"] = tools
        request = Request(self.url + "/api/chat", json.dumps(body).encode(),
                          {"Content-Type": "application/json"})
        try:
            with urlopen(request, timeout=120) as response:
                return json.load(response)["message"]
        except (HTTPError, URLError, TimeoutError, KeyError, ValueError) as exc:
            raise ModelUnavailable(f"Ollama 请求失败，请检查 {self.url} 和模型 {self.model}。{exc}") from exc


def smoke_test(client):
    history = []
    for prompt in ("请记住我的工单号 C17。", "上一条我给你的工单号是什么？"):
        history.append(dict(role="user", content=prompt))
        start = time.monotonic()
        reply = client.chat(history)
        history.append(reply)
        print(f"{time.monotonic() - start:.2f}s  {reply['content']}")
    return "C17" in history[-1]["content"].upper()
