from datetime import date, datetime, timedelta

from sqlalchemy import Column, DateTime, ForeignKey, Integer, MetaData, String, Table, select
from sqlalchemy.dialects.sqlite import insert
from sqlalchemy.engine import Connection, Engine

metadata = MetaData()
orders = Table(
    "orders", metadata,
    Column("id", String, primary_key=True),
    Column("customer", String, nullable=False, index=True),
    Column("store", String, nullable=False),
    Column("placed_at", DateTime, nullable=False),
)
events = Table(
    "events", metadata,
    Column("id", Integer, primary_key=True),
    Column("order_id", ForeignKey("orders.id"), nullable=False, index=True),
    Column("at", DateTime, nullable=False),
    Column("status", String, nullable=False),
)


def seed_demo(engine: Engine) -> None:
    """All demo shops use Asia/Shanghai wall-clock times."""
    metadata.create_all(engine)
    rows = [
        ("T201", "A", "早餐铺", "2026-11-27 09:20", "已送达", "2026-11-27 09:48"),
        ("T202", "A", "面馆", "2026-11-28 12:10", "已送达", "2026-11-28 12:42"),
        ("T203", "A", "鲜果超市", "2026-11-28 18:40", "骑手已取货，配送中", "2026-11-28 19:05"),
        ("T204", "B", "便利店", "2026-11-28 20:00", "备货中", "2026-11-28 20:03"),
    ]
    with engine.begin() as db:
        for number, (oid, owner, shop, placed, status, at) in enumerate(rows, 1):
            db.execute(insert(orders).values(id=oid, customer=owner, store=shop,
                       placed_at=datetime.fromisoformat(placed)).on_conflict_do_nothing())
            db.execute(insert(events).values(id=number, order_id=oid, at=datetime.fromisoformat(at),
                       status=status).on_conflict_do_nothing())


def find_orders(db: Connection, customer: str, *, rank: int | None = None,
                day: date | None = None, minute: str | None = None) -> list[dict]:
    latest_status = (select(events.c.status).where(events.c.order_id == orders.c.id)
                     .order_by(events.c.at.desc(), events.c.id.desc()).limit(1).scalar_subquery())
    q = select(orders.c.id, orders.c.store, orders.c.placed_at, latest_status.label('status')).where(orders.c.customer == customer)
    q = q.order_by(orders.c.placed_at.desc(), orders.c.id.desc())
    if rank is not None:
        q = q.offset(rank - 1).limit(1)
    else:
        start = datetime.fromisoformat(f"{day}T{minute or '00:00'}")
        end = start + (timedelta(minutes=1) if minute else timedelta(days=1))
        q = q.where(orders.c.placed_at >= start, orders.c.placed_at < end)
    return [dict(id=r.id, store=r.store, status=r.status or "暂无履约记录", placed_at=r.placed_at.isoformat(timespec="minutes"))
            for r in db.execute(q)]


def get_order(db: Connection, customer: str, order_id: str) -> dict | None:
    row = db.execute(select(orders).where(orders.c.customer == customer, orders.c.id == order_id)).first()
    if row is None:
        return None
    event = db.execute(select(events.c.status, events.c.at).where(events.c.order_id == row.id)
                       .order_by(events.c.at.desc(), events.c.id.desc()).limit(1)).first()
    return dict(id=row.id, store=row.store, placed_at=row.placed_at.isoformat(timespec="minutes"),
                status=event.status if event else "暂无履约记录",
                event_at=event.at.isoformat(timespec="minutes") if event else None)
