import json
import time
from datetime import date, time as clock_time

from . import repository
from .selection import ORDER_ID, candidate_position, choose_candidate, selector


def tool(name, description, properties, required=()):
    return {"type": "function", "function": {"name": name, "description": description,
            "parameters": {"type": "object", "properties": properties, "required": list(required)}}}


TOOLS = [
    tool("find_orders", "按下单顺位或日期定位本人的订单。最新 rank=1，第二新 rank=2。日期按 YYYY-MM-DD；时间按 HH:MM。",
         {"rank": {"type": "integer"}, "date": {"type": "string"}, "time": {"type": "string"}}),
    tool("get_order", "顾客给出了订单号，查询此订单的履约详情。",
         {"order_id": {"type": "string"}}, ["order_id"]),
]


class Conversation:
    def __init__(self, engine, customer, today, model=None):
        self.engine = engine
        self.customer = customer
        self.today = today
        self.model = model
        self.pending = []
        self.trace = []

    def lookup(self, name, args, caller):
        start = time.monotonic()
        with self.engine.connect() as db:
            if name == "get_order":
                result = repository.get_order(db, self.customer, args["order_id"])
            else:
                day = date.fromisoformat(args["date"]) if "date" in args else None
                result = repository.find_orders(db, self.customer, rank=args.get("rank"),
                                                day=day, minute=args.get("time"))
        self.trace.append(dict(caller=caller, tool=name, arguments=args, result=result,
                               ms=round((time.monotonic() - start) * 1000, 2)))
        return result

    def candidates_reply(self):
        return "你指的是哪一笔？" + "；".join(
            f"{i}. {r['placed_at'].replace('T', ' ')} {r['store']}（{r['id']}）"
            for i, r in enumerate(self.pending, 1))

    def detail(self, args, caller):
        row = self.lookup("get_order", args, caller)
        if row is None:
            return "当前顾客查不到这笔订单。"
        when = (row["event_at"] or "").replace("T", " ")
        return f"{row['store']}的订单 {row['id']}，{when} {row['status']}。"

    @staticmethod
    def usable_proposal(function, text):
        name = function.get("name")
        args = function.get("arguments")
        if not isinstance(args, dict):
            return None
        if name == "get_order" and set(args) == {"order_id"}:
            ids = {match.group().upper() for match in ORDER_ID.finditer(text)}
            if isinstance(args["order_id"], str) and args["order_id"].upper() in ids:
                return name, {"order_id": args["order_id"].upper()}
        if name == "find_orders":
            if set(args) == {"rank"} and type(args["rank"]) is int and 1 <= args["rank"] <= 2147483647:
                return name, args
            if set(args) in ({"date"}, {"date", "time"}):
                try:
                    normalized = {"date": date.fromisoformat(args["date"]).isoformat()}
                    if "time" in args:
                        normalized["time"] = clock_time.fromisoformat(args["time"]).strftime("%H:%M")
                    return name, normalized
                except (ValueError, TypeError):
                    pass
        return None

    def ask(self, text):
        self.trace = []
        try:
            explicit = selector(text, self.today)
            if self.pending and (explicit is None or candidate_position(text)):
                matches = choose_candidate(text, self.pending)
                if len(matches) == 1:
                    self.pending = []
                    return self.detail({"order_id": matches[0]["id"]}, "candidate")
                if matches:
                    self.pending = matches
                return self.candidates_reply()
        except ValueError:
            return "请核对日期、时间或订单顺位，例如 11 月 28 日 12:10，或第二笔订单。"
        self.pending = []
        selected = explicit
        caller = "rules"
        instruction = (
            "你是查单工具路由器。每次只调用一个工具；先调用再等系统返回数据。"
            "最新、最近第一单 → find_orders(rank=1)；第N笔或第N新 → find_orders(rank=N)；"
            "按日期只填date，可加time；已知单号 → get_order(order_id=单号)。"
            f"禁止混用顺位和日期。今天是{self.today}。请直接调用，不要输出解释。"
        )
        messages = [{"role": "system", "content": instruction},
                    {"role": "user", "content": text}]
        if self.model:
            choice = self.model.chat(messages, TOOLS)
            calls = choice.get("tool_calls") or []
            function = calls[0].get("function", {}) if len(calls) == 1 else {}
            proposed = self.usable_proposal(function, text)
            if proposed is not None and (explicit is None or proposed == explicit):
                selected = proposed
                caller = "model"
            else:
                caller = "validated-selector"
            self.trace.append(dict(model_calls=calls, accepted=caller == "model"))
        if selected is None:
            return "想查最近第几笔、哪天的订单，还是知道订单号？"
        name, args = selected
        if name == "get_order":
            reply = self.detail(args, caller)
        else:
            found = self.lookup(name, args, caller)
            if len(found) > 1:
                self.pending = found
                return self.candidates_reply()
            if not found:
                return "没有查到符合这个条件的订单。可以换一个日期或顺位。"
            reply = self.detail({"order_id": found[0]["id"]}, "service")
        if self.model and caller == "model":
            messages.append(choice)
            observed = [event for event in self.trace if "tool" in event]
            messages.append({"role": "tool", "tool_name": name,
                             "content": json.dumps({"observations": observed, "customer_reply": reply}, ensure_ascii=False)})
            messages.append({"role": "user", "content": "请原样输出 customer_reply。"})
            wording = self.model.chat(messages).get("content", "").strip()
            self.trace.append(dict(model_answer_matched=wording == reply))
            if wording == reply:
                return wording
        return reply
