"""RUN_OLLAMA=1 enables model integration checks; only synthetic demo data is used."""
import json
import os
import unittest
from datetime import date, datetime
from pathlib import Path

from sqlalchemy import create_engine, insert

from retail_agent import repository
from retail_agent.ollama import Ollama
from retail_agent.service import Conversation


@unittest.skipUnless(os.environ.get("RUN_OLLAMA") == "1", "requires a running local Ollama model")
class LiveOrdersTest(unittest.TestCase):
    def test_real_lookup_and_recovery_of_selected_candidate(self):
        engine = create_engine("sqlite://")
        self.addCleanup(engine.dispose)
        repository.seed_demo(engine)
        agent = Conversation(engine, "A", date(2026, 11, 28), Ollama())
        report = []
        cases = [
            ("我的最新订单到哪了", "T203"),
            ("查我第二新的订单", "T202"),
            ("我的第二个订单", "T202"),
            ("我的第四单", "没有查到"),
            ("11月28日12:10下的单", "T202"),
            ("11月28日的订单", "哪一笔"),
            ("超市那单", "T203"),
            ("11月26日的订单", "没有查到"),
            ("查 T204", "查不到"),
            ("查 T203", "配送中"),
            ("查 T203", "已送达"),
        ]
        for index, (question, expected) in enumerate(cases):
            if index == len(cases) - 1:
                with engine.begin() as db:
                    db.execute(insert(repository.events).values(order_id="T203", status="已送达",
                               at=datetime(2026, 11, 28, 20, 5)))
            answer = agent.ask(question)
            report.append(dict(case=index + 1, question=question, answer=answer, events=agent.trace))
            with self.subTest(question=question, case=index + 1):
                self.assertIn(expected, answer)
                self.assertTrue(any("tool" in e for e in agent.trace))
        target = Path(".runtime/live-orders.json")
        target.parent.mkdir(exist_ok=True)
        target.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        self.assertTrue(any(e.get("caller") == "model" for row in report for e in row["events"]))
