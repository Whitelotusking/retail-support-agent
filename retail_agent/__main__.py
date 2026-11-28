import argparse
import json
import sys
from datetime import date, datetime
from pathlib import Path
from uuid import uuid4
from zoneinfo import ZoneInfo

from sqlalchemy import URL, create_engine

from .ollama import ModelUnavailable, Ollama, smoke_test
from .repository import seed_demo
from .service import Conversation


def main():
    parser = argparse.ArgumentParser(description="即时零售客服 · 教学账号 A 或 B")
    parser.add_argument("--customer", choices=["A", "B"], default="A")
    parser.add_argument("--mode", choices=["ollama", "rules"], default="ollama")
    parser.add_argument("--today", type=date.fromisoformat, help="固定相对日期，格式 YYYY-MM-DD")
    parser.add_argument("--database", type=Path, default=Path(".runtime/orders.sqlite"))
    parser.add_argument("--trace", action="store_true")
    parser.add_argument("--smoke-model", action="store_true")
    parser.add_argument("messages", nargs="*", help="在同一会话中依次发送的消息")
    args = parser.parse_args()
    try:
        if args.smoke_model:
            return 0 if smoke_test(Ollama()) else 1
        args.database.parent.mkdir(parents=True, exist_ok=True)
        engine = create_engine(URL.create("sqlite", database=str(args.database)))
        seed_demo(engine)
        session = Conversation(engine, args.customer,
                               args.today or datetime.now(ZoneInfo("Asia/Shanghai")).date(),
                               Ollama() if args.mode == "ollama" else None)

        def send(message):
            request_id = uuid4().hex[:12]
            print(session.ask(message))
            if args.trace:
                print(json.dumps(dict(request_id=request_id, events=session.trace), ensure_ascii=False))

        if args.messages:
            for message in args.messages:
                send(message)
        else:
            print(f"顾客 {args.customer} · 查询订单。输入 /quit 退出。")
            while True:
                try:
                    message = input("你 > ").strip()
                except EOFError:
                    break
                if message == "/quit":
                    break
                if message:
                    send(message)
    except ModelUnavailable as error:
        print(error, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
