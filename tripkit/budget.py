"""Structured budget (R-D17): each item has a number; the page text and the total are derived from it.

An item is {item, note?, amount, approx?: "from" | "about" | "exact", source?}. The old form, [item, note, "text"],
still renders but validate asks for numbers.
"""
import re

APPROX = {"from": "{} 起", "about": "约 {}", "exact": "{}"}


def _num(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def _items(budget):
    return budget if isinstance(budget, list) else []


def money(n):
    return f"¥{n:,.0f}"


def is_item(x):
    return isinstance(x, dict)


def display_rows(budget):
    rows = []
    for x in _items(budget):
        if is_item(x):
            amt = x.get("amount")
            text = APPROX.get(x.get("approx", "exact"), "{}").format(money(amt)) if _num(amt) else str(amt or "")
            rows.append([str(x.get("item", "")), str(x.get("note", "")), text])
        elif isinstance(x, list) and len(x) == 3:
            rows.append([str(v) for v in x])
    return rows


def total(budget):
    """The total line, or "" when the budget is not structured."""
    budget = _items(budget)
    items = [x for x in budget if is_item(x) and _num(x.get("amount"))]
    if not items or len(items) != len(budget):
        return ""
    s = money(sum(x["amount"] for x in items))
    kinds = {x.get("approx", "exact") for x in items}
    if "from" in kinds:
        return f"约 {s} 起" if len(kinds) > 1 else f"{s} 起"
    return f"约 {s}" if "about" in kinds else s


def issues(summary):
    """Warnings for validate."""
    summary = summary if isinstance(summary, dict) else {}
    raw = summary.get("budget") or []
    out = [] if isinstance(raw, list) else [f"summary.budget should be a list of items, got {type(raw).__name__}"]
    budget = _items(raw)
    if any(not is_item(x) for x in budget):
        out.append("budget amounts are text; write each item as {item, note, amount, approx} so the total can be computed")
    for x in budget:
        if is_item(x) and not _num(x.get("amount")):
            out.append(f"budget item '{x.get('item')}' has a non-numeric amount {x.get('amount')!r}")
    computed = total(budget)
    written = str(summary.get("total") or "")
    a, b = _first_number(computed), _first_number(written)
    if a and b is not None and abs(a - b) / a > 0.05:
        out.append(f"summary.total says {written} but the items add up to {computed}; drop total and let it be computed")
    return out


def _first_number(text):
    """The amount in a total line: the number after ¥ when there is one ("2 人共约 ¥4,400" is 4400)."""
    m = re.search(r"¥\s*(\d[\d,]*(?:\.\d+)?)", text) or re.search(r"(\d[\d,]*(?:\.\d+)?)", text)
    return float(m.group(1).replace(",", "")) if m else None
