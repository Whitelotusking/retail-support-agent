"""第 00 课的独立 SQLite 练习。每次运行使用一份新样本。"""

import argparse
import sqlite3
from contextlib import closing
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--customer", choices=("A", "B"), required=True)
    parser.add_argument("--order", required=True)
    parser.add_argument(
        "--delivered",
        action="store_true",
        help="在这次练习的内存数据库中将 O1001 改成已送达",
    )
    args = parser.parse_args()

    seed = Path(__file__).with_name("orders.sql").read_text(encoding="utf-8")
    with closing(sqlite3.connect(":memory:")) as db:
        db.executescript(seed)
        if args.delivered:
            db.execute(
                "UPDATE orders SET delivery_status = ? WHERE id = ?",
                ("已送达", "O1001"),
            )
        row = db.execute(
            "SELECT id, delivery_status FROM orders WHERE id = ? AND customer_id = ?",
            (args.order, args.customer),
        ).fetchone()

    if row is None:
        print("当前顾客查不到这笔订单")
    else:
        print(f"{row[0]} | {row[1]}")


if __name__ == "__main__":
    main()
