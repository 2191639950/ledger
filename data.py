import json
import os
import uuid
from datetime import datetime
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "records.json")
VALID_TYPES = ("income", "expense")
MONEY_QUANTUM = Decimal("0.01")


def _invalid(message):
    return None, message


def parse_amount(value):
    try:
        amount = Decimal(str(value).strip())
    except (InvalidOperation, AttributeError, ValueError):
        return None, "金额必须是有效数字"

    if not amount.is_finite():
        return None, "金额必须是有效数字"
    if amount <= 0:
        return None, "金额必须大于 0"

    if amount.as_tuple().exponent < -2:
        return None, "金额最多保留两位小数"

    try:
        amount = amount.quantize(MONEY_QUANTUM, rounding=ROUND_HALF_UP)
    except InvalidOperation:
        return None, "金额数值过大"

    return amount, None


def validate_date(value):
    if not isinstance(value, str):
        return False
    try:
        parsed = datetime.strptime(value, "%Y-%m-%d")
    except ValueError:
        return False
    return parsed.strftime("%Y-%m-%d") == value


def validate_record(record):
    if not isinstance(record, dict):
        return False, "记录必须是对象"

    record_type = record.get("type")
    if record_type not in VALID_TYPES:
        return False, "type 必须是 income 或 expense"

    date = record.get("date")
    if not validate_date(date):
        return False, "日期格式不合法，应为 YYYY-MM-DD"

    amount, error = parse_amount(record.get("amount"))
    if error:
        return False, error

    category = record.get("category")
    if not isinstance(category, str) or not category.strip():
        return False, "分类不能为空"

    note = record.get("note", "")
    if not isinstance(note, str):
        return False, "备注必须是字符串"

    return True, "校验通过"


def load_data(path=DATA_FILE):
    try:
        with open(path, "r", encoding="utf-8") as file:
            data = json.load(file)
        if not isinstance(data, list):
            return []
        return [record for record in data if isinstance(record, dict)]
    except (OSError, json.JSONDecodeError, UnicodeDecodeError):
        return []


def save_data(records, path=DATA_FILE):
    if not isinstance(records, list):
        return False, "数据必须是记录列表"

    try:
        directory = os.path.dirname(os.path.abspath(path))
        os.makedirs(directory, exist_ok=True)
        temporary_path = path + ".tmp"
        with open(temporary_path, "w", encoding="utf-8") as file:
            json.dump(records, file, ensure_ascii=False, indent=2)
        os.replace(temporary_path, path)
        return True, "保存成功"
    except (OSError, TypeError, ValueError) as exc:
        return False, "保存失败：{}".format(exc)


def add_record(date, record_type=None, category=None, amount=None, note="", path=DATA_FILE):
    if isinstance(date, dict):
        record_data = date
        path = record_type if isinstance(record_type, str) else path
        date = record_data.get("date")
        record_type = record_data.get("type")
        category = record_data.get("category")
        amount = record_data.get("amount")
        note = record_data.get("note", "")

    amount_decimal, amount_error = parse_amount(amount)
    if amount_error:
        return _invalid(amount_error)

    record = {
        "id": str(uuid.uuid4()),
        "date": date,
        "type": record_type,
        "category": category.strip() if isinstance(category, str) else category,
        "amount": format(amount_decimal, ".2f"),
        "note": note,
    }

    valid, error = validate_record(record)
    if not valid:
        return _invalid(error)

    records = load_data(path)
    records.append(record)
    saved, save_error = save_data(records, path)
    if not saved:
        return _invalid(save_error)
    return record, None


def delete_record(record_id, path=DATA_FILE):
    if not isinstance(record_id, str) or not record_id.strip():
        return False, "记录 ID 不能为空"

    records = load_data(path)
    remaining = [record for record in records if record.get("id") != record_id]
    if len(remaining) == len(records):
        return False, "未找到指定记录"

    saved, error = save_data(remaining, path)
    if not saved:
        return False, error
    return True, "删除成功"


def query_records(
    date=None,
    month=None,
    record_type=None,
    category=None,
    records=None,
    path=DATA_FILE,
):
    if records is None:
        records = load_data(path)
    if not isinstance(records, list):
        return []

    if month is not None:
        if not isinstance(month, str) or len(month) != 7:
            return []
        try:
            datetime.strptime(month, "%Y-%m")
        except ValueError:
            return []

    results = []
    for record in records:
        if not isinstance(record, dict):
            continue
        if date is not None and record.get("date") != date:
            continue
        if month is not None and str(record.get("date", ""))[:7] != month:
            continue
        if record_type is not None and record.get("type") != record_type:
            continue
        if category is not None and record.get("category") != category:
            continue
        results.append(record)

    return sorted(results, key=lambda item: str(item.get("date", "")), reverse=True)
