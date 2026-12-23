import argparse
import sys

import data


def build_parser():
    parser = argparse.ArgumentParser(
        prog="python ledger.py",
        description="本地记账小工具",
    )
    subparsers = parser.add_subparsers(dest="command")

    add_parser = subparsers.add_parser("add", help="添加一条记账记录")
    add_parser.add_argument("--date", required=True, help="日期，格式 YYYY-MM-DD")
    add_parser.add_argument(
        "--type",
        required=True,
        choices=data.VALID_TYPES,
        help="记录类型：income 或 expense",
    )
    add_parser.add_argument("--category", required=True, help="分类")
    add_parser.add_argument("--amount", required=True, help="金额，最多两位小数")
    add_parser.add_argument("--note", default="", help="备注")

    list_parser = subparsers.add_parser("list", help="列出记账记录")
    list_parser.add_argument("--date", help="按日期筛选，格式 YYYY-MM-DD")
    list_parser.add_argument("--month", help="按月份筛选，格式 YYYY-MM")
    list_parser.add_argument(
        "--type",
        choices=data.VALID_TYPES,
        help="按类型筛选：income 或 expense",
    )
    list_parser.add_argument("--category", help="按分类筛选")

    delete_parser = subparsers.add_parser("delete", help="删除一条记账记录")
    delete_parser.add_argument("id", help="要删除的记录 ID")

    return parser


def print_records(records):
    if not records:
        print("暂无记账记录")
        return

    print("日期        类型     分类     金额     备注")
    print("----------  -------  -------  -------  ----------------")
    for record in records:
        print(
            "{date:<10}  {type:<7}  {category:<7}  {amount:<7}  {note}".format(
                date=record.get("date", ""),
                type=record.get("type", ""),
                category=record.get("category", ""),
                amount=record.get("amount", ""),
                note=record.get("note", ""),
            )
        )
        print("ID: {}".format(record.get("id", "")))


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "add":
        record, error = data.add_record(
            date=args.date,
            record_type=args.type,
            category=args.category,
            amount=args.amount,
            note=args.note,
        )
        if error:
            print("错误：{}".format(error))
            return 1
        print("添加成功")
        print("ID: {}".format(record["id"]))
        return 0

    if args.command == "list":
        records = data.query_records(
            date=args.date,
            month=args.month,
            record_type=args.type,
            category=args.category,
        )
        print_records(records)
        return 0

    if args.command == "delete":
        deleted, error = data.delete_record(args.id)
        if not deleted:
            print("错误：{}".format(error))
            return 1
        print("删除成功")
        return 0

    parser.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
