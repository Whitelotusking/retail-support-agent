import unittest
from datetime import date, datetime

from sqlalchemy import create_engine, insert, update

from retail_agent import repository as repo
from retail_agent.service import Conversation


class OrderLookupTest(unittest.TestCase):
    def setUp(self):
        self.engine = create_engine("sqlite://")
        repo.seed_demo(self.engine)
        self.chat = Conversation(self.engine, "A", date(2026, 11, 28))
        self.addCleanup(self.engine.dispose)

    def test_rank_scoped_and_formulations(self):
        for prompt, expected in [("最新的订单到哪了", "T203"), ("倒数第二新订单", "T202"),
                                 ("我的第二个订单", "T202"), ("我的第3笔", "T201")]:
            with self.subTest(prompt=prompt):
                self.assertIn(expected, self.chat.ask(prompt))
                self.assertEqual(self.chat.trace[-1]["result"]["id"], expected)
        self.assertIn("没有查到", self.chat.ask("我的第四单"))

    def test_date_time_and_relative(self):
        for prompt in ["11月28日中午12:10的订单", "11 月 28 日 12:10", "2026-11-28 12:10", "今天12点10分", "11月28日中午十二点十分"]:
            with self.subTest(prompt=prompt):
                self.assertIn("T202", self.chat.ask(prompt))
        self.assertIn("T201", self.chat.ask("昨天的订单"))
        self.assertIn("没有查到", self.chat.ask("11月26日"))
        self.assertIn("核对", self.chat.ask("2月30日"))

    def test_clarification_and_scoping(self):
        answer = self.chat.ask("11月28日的订单")
        self.assertIn("面馆", answer)
        self.assertIn("鲜果超市", answer)
        self.assertNotIn("T204", answer)
        self.assertEqual([e["tool"] for e in self.chat.trace], ["find_orders"])
        self.assertIn("哪一笔", self.chat.ask("我记不清"))
        self.assertIn("骑手已取货", self.chat.ask("超市那单"))
        self.assertEqual(self.chat.trace[-1]["arguments"], {"order_id": "T203"})

    def test_fresh_read_and_access(self):
        self.assertEqual(self.chat.ask("查T204"), self.chat.ask("查T999"))
        self.assertIn("配送中", self.chat.ask("查T203"))
        with self.engine.begin() as db:
            db.execute(insert(repo.events).values(order_id="T203", at=datetime(2026, 11, 28, 20), status="已送达"))
        self.assertIn("已送达", self.chat.ask("查T203"))

    def test_tie_break_and_same_minute(self):
        with self.engine.begin() as db:
            db.execute(update(repo.orders).where(repo.orders.c.id == "T202")
                       .values(placed_at=datetime(2026, 11, 28, 18, 40)))
        self.assertIn("T203", self.chat.ask("最新一单"))
        self.assertIn("哪一笔", self.chat.ask("11月28日18:40"))
        self.assertIn("T202", self.chat.ask("第二个"))

    def test_model_proposal_cannot_override_customer_or_explicit_rank(self):
        class WrongModel:
            def chat(self, messages, tools):
                return {"tool_calls": [{"function": {"name": "get_order",
                        "arguments": {"order_id": "T204", "customer": "B"}}}]}
        self.chat.model = WrongModel()
        answer = self.chat.ask("我的第二个订单")
        self.assertIn("T202", answer)
        self.assertNotIn("T204", answer)
        self.assertEqual(self.chat.trace[1]["caller"], "validated-selector")

    def test_new_explicit_query_replaces_pending(self):
        self.chat.ask("11月28日的订单")
        self.assertIn("早餐铺", self.chat.ask("昨天的订单"))
        self.assertFalse(self.chat.pending)

    def test_minute_cutoff_and_date_boundary(self):
        with self.engine.begin() as db:
            db.execute(update(repo.orders).where(repo.orders.c.id == "T202")
                       .values(placed_at=datetime(2026, 11, 28, 12, 10, 59)))
            db.execute(update(repo.orders).where(repo.orders.c.id == "T203")
                       .values(placed_at=datetime(2026, 11, 29, 0, 0)))
        self.assertIn("T202", self.chat.ask("11月28日12:10"))
        self.assertNotIn("T203", self.chat.ask("11月28日的订单"))

    def test_valid_model_tool_for_paraphrase(self):
        class Model:
            def chat(self, messages, tools=None):
                if tools:
                    return {"role": "assistant", "tool_calls": [{"function": {
                        "name": "find_orders", "arguments": {"rank": 2}}}]}
                return {"content": "随意生成的状态"}
        self.chat.model = Model()
        self.assertIn("T202", self.chat.ask("按新旧排，排在亚军的那笔呢"))
        self.assertEqual(self.chat.trace[1]["caller"], "model")
        self.assertFalse(self.chat.trace[-1]["model_answer_matched"])
