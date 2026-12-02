"""Structured budget (R-D17): each item has a number; the page text and the total are derived from it.

An item is {item, note?, amount, approx?: "from" | "about" | "exact", source?}. The old form, [item, note, "text"],
still renders but validate asks for numbers.
"""
import re

APPROX = {"from": "{} 起", "about": "约 {}", "exact": "{}"}


def money(n):
    return f"¥{n:,.0f}"


def is_item(x):
    return isinstance(x, dict)


def display_rows(budget):
    rows = []
    for x in budget or []:
        if is_item(x):
            amt = x.get("amount")
            text = APPROX.get(x.get("approx", "exact"), "{}").format(money(amt)) if isinstance(amt, (int, float)) else str(amt or "")
            rows.append([str(x.get("item", "")), str(x.get("note", "")), text])
        elif isinstance(x, list) and len(x) == 3:
            rows.append([str(v) for v in x])
    return rows


def total(budget):
    """The total line, or "" when the budget is not structured."""
    items = [x for x in budget or [] if is_item(x) and isinstance(x.get("amount"), (int, float))]
    if not items or len(items) != len(budget):
        return ""
    s = money(sum(x["amount"] for x in items))
    kinds = {x.get("approx", "exact") for x in items}
    if "from" in kinds:
        return f"约 {s} 起" if len(kinds) > 1 else f"{s} 起"
    return f"约 {s}" if "about" in kinds else s


def issues(summary):
    """Warnings for validate."""
    budget = (summary or {}).get("budget") or []
    out = []
    if any(not is_item(x) for x in budget):
        out.append("budget amounts are text; write each item as {item, note, amount, approx} so the total can be computed")
    for x in budget:
        if is_item(x) and not isinstance(x.get("amount"), (int, float)):
            out.append(f"budget item '{x.get('item')}' has a non-numeric amount {x.get('amount')!r}")
    computed = total(budget)
    written = str((summary or {}).get("total") or "")
    a, b = _first_number(computed), _first_number(written)
    if a and b is not None and abs(a - b) / a > 0.05:
        out.append(f"summary.total says {written} but the items add up to {computed}; drop total and let it be computed")
    return out


def _first_number(text):
    m = re.search(r"\d[\d,]*(\.\d+)?", text)
    return float(m.group().replace(",", "")) if m else None
