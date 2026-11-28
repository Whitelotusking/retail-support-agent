"""Interpret the explicit lookup forms supported by the demo."""
import re
from datetime import date, time, timedelta

DIGITS = "零一二三四五六七八九"
NUM = r"[0-9零〇一二两三四五六七八九十百千]+"
ORDER_ID = re.compile(r"(?<![A-Za-z0-9])[A-Za-z]{1,5}[0-9]+(?![A-Za-z0-9])")
CLOCK = re.compile(r"(?:(凌晨|早上|上午|中午|下午|晚上)\s*)?(\d{1,2})(?:[:：](\d{2})|[点时](半|\d{1,2}分?)?)")
CALENDAR = re.compile(r"(?:(\d{4})[年/-])?(\d{1,2})[月/-](\d{1,2})(?:日|号)?")


def number(value: str) -> int:
    if value.isascii() and value.isdigit():
        return int(value)
    value = value.replace("两", "二").replace("〇", "零")
    total = current = 0
    for char in value:
        if char in DIGITS:
            current = current * 10 + DIGITS.index(char)
        elif char in "十百千":
            total += (current or 1) * {"十": 10, "百": 100, "千": 1000}[char]
            current = 0
        else:
            raise ValueError("请用一个正整数表示订单顺位。")
    return total + current


def clock_in(text: str) -> str | None:
    # Spoken clocks such as “下午六点四十分” use the same minute interval.
    text = re.sub(r"([零〇一二两三四五六七八九十]+)(?=[点时分])",
                  lambda m: str(number(m[1])), text)
    match = CLOCK.search(text)
    if not match:
        return None
    period, hour_text, colon_minute, cn_minute = match.groups()
    hour = int(hour_text)
    if period in ("中午", "下午", "晚上") and 1 <= hour < 12:
        hour += 12
    if period == "凌晨" and hour == 12:
        hour = 0
    minute = 30 if cn_minute == "半" else int((colon_minute or cn_minute or "0").rstrip("分"))
    return time(hour, minute).strftime("%H:%M")


def selector(text: str, today: date):
    oid = ORDER_ID.search(text)
    if oid:
        return "get_order", {"order_id": oid.group().upper()}
    text = re.sub(r"(?<=\d)\s+(?=[年月日号点时])|(?<=[年月])\s+(?=\d)", "", text)
    calendar = CALENDAR.search(text)
    day = None
    if calendar:
        year, month, daynum = calendar.groups()
        day = date(int(year or today.year), int(month), int(daynum))
    else:
        for word, days in (("今天", 0), ("昨天", 1), ("前天", 2)):
            if word in text:
                day = today - timedelta(days=days)
                break
    if day:
        args = {"date": day.isoformat()}
        minute = clock_in(text)
        if minute:
            args["time"] = minute
        return "find_orders", args
    ordinal = re.search(r"第\s*(" + NUM + r")", text)
    if ordinal:
        rank = number(ordinal[1])
        if not 1 <= rank <= 2147483647:
            raise ValueError("订单顺位请从 1 开始。")
        return "find_orders", {"rank": rank}
    if any(word in text for word in ("最新", "最近一", "最近的", "上一单", "刚下的")):
        return "find_orders", {"rank": 1}
    return None


def candidate_position(text):
    return re.fullmatch(r"\s*第(" + NUM + r")(?:个|笔|单|家)(?:吧|的)?[。！!？?]?\s*", text)


def choose_candidate(text, candidates):
    """Resolve a follow-up only within the customer's previous candidate list."""
    selected = ORDER_ID.search(text)
    if selected:
        return [r for r in candidates if r["id"] == selected.group().upper()]
    position = candidate_position(text)
    if position:
        n = number(position[1])
        return candidates[n-1:n] if 1 <= n <= len(candidates) else []
    minute = clock_in(text)
    keywords = re.sub(r"(?:我要查|我选|查一下|就是|那[一家笔个单]*|的订单|的那个|的|吧|[，。？！\s])", "", text)
    by_store = [r for r in candidates if r["store"] in text or (keywords and keywords in r["store"])]
    if minute:
        return [r for r in (by_store or candidates) if r["placed_at"].endswith("T" + minute)]
    return by_store
