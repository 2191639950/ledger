from datetime import datetime
from decimal import Decimal

import data


MONEY_QUANTUM = Decimal("0.01")


def format_money(amount):
    amount = Decimal(amount).quantize(MONEY_QUANTUM)
    return format(amount, ".2f")


def _valid_records(records):
    if not isinstance(records, list):
        return []
    return [record for record in records if isinstance(record, dict)]


def _valid_month(month):
    if not isinstance(month, str) or len(month) != 7:
        return False
    try:
        datetime.strptime(month, "%Y-%m")
    except ValueError:
        return False
    return datetime.strptime(month, "%Y-%m").strftime("%Y-%m") == month


def _record_amount(record):
    amount, error = data.parse_amount(record.get("amount"))
    if error:
        return None
    return amount


def monthly_summary(month, records=None, path=data.DATA_FILE):
    if not _valid_month(month):
        return None, "月份格式不合法，应为 YYYY-MM"
    if records is None:
        records = data.load_data(path)

    income = Decimal("0.00")
    expense = Decimal("0.00")
    for record in _valid_records(records):
        if str(record.get("date", ""))[:7] != month:
            continue
        amount = _record_amount(record)
        if amount is None:
            continue
        if record.get("type") == "income":
            income += amount
        elif record.get("type") == "expense":
            expense += amount

    result = {
        "month": month,
        "income": format_money(income),
        "expense": format_money(expense),
        "balance": format_money(income - expense),
    }
    return result, None


def category_summary(record_type=None, month=None, records=None, path=data.DATA_FILE):
    if record_type not in (None, "income", "expense"):
        return None, "type 必须是 income 或 expense"
    if month is not None and not _valid_month(month):
        return None, "月份格式不合法，应为 YYYY-MM"
    if records is None:
        records = data.load_data(path)

    totals = {}
    for record in _valid_records(records):
        if record_type is not None and record.get("type") != record_type:
            continue
        if month is not None and str(record.get("date", ""))[:7] != month:
            continue

        amount = _record_amount(record)
        if amount is None:
            continue
        category = record.get("category")
        if not isinstance(category, str) or not category.strip():
            continue
        totals[category] = totals.get(category, Decimal("0.00")) + amount

    result = {
        category: format_money(total)
        for category, total in sorted(totals.items(), key=lambda item: item[0])
    }
    return result, None


def balance(records=None, path=data.DATA_FILE):
    if records is None:
        records = data.load_data(path)

    income = Decimal("0.00")
    expense = Decimal("0.00")
    for record in _valid_records(records):
        amount = _record_amount(record)
        if amount is None:
            continue
        if record.get("type") == "income":
            income += amount
        elif record.get("type") == "expense":
            expense += amount

    return {
        "income": format_money(income),
        "expense": format_money(expense),
        "balance": format_money(income - expense),
    }
