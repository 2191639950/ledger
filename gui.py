import tkinter as tk
from tkinter import messagebox, ttk
from datetime import date

import data
import report


class LedgerApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("本地记账小工具")
        self.geometry("920x620")
        self.minsize(820, 560)

        self._build_ui()
        self.refresh()

    def _build_ui(self):
        form = ttk.LabelFrame(self, text="新增记录", padding=10)
        form.pack(fill="x", padx=10, pady=(10, 5))

        ttk.Label(form, text="日期").grid(row=0, column=0, padx=5, pady=5)
        self.date_var = tk.StringVar(value=date.today().strftime("%Y-%m-%d"))
        ttk.Entry(form, textvariable=self.date_var, width=14).grid(
            row=0, column=1, padx=5, pady=5
        )

        ttk.Label(form, text="类型").grid(row=0, column=2, padx=5, pady=5)
        self.type_var = tk.StringVar(value="expense")
        ttk.Combobox(
            form,
            textvariable=self.type_var,
            values=("income", "expense"),
            state="readonly",
            width=12,
        ).grid(row=0, column=3, padx=5, pady=5)

        ttk.Label(form, text="分类").grid(row=0, column=4, padx=5, pady=5)
        self.category_var = tk.StringVar()
        ttk.Entry(form, textvariable=self.category_var, width=14).grid(
            row=0, column=5, padx=5, pady=5
        )

        ttk.Label(form, text="金额").grid(row=0, column=6, padx=5, pady=5)
        self.amount_var = tk.StringVar()
        ttk.Entry(form, textvariable=self.amount_var, width=12).grid(
            row=0, column=7, padx=5, pady=5
        )

        ttk.Label(form, text="备注").grid(row=1, column=0, padx=5, pady=5)
        self.note_var = tk.StringVar()
        ttk.Entry(form, textvariable=self.note_var, width=45).grid(
            row=1, column=1, columnspan=5, padx=5, pady=5, sticky="w"
        )
        ttk.Button(form, text="添加", command=self.add_record).grid(
            row=1, column=7, padx=5, pady=5
        )

        summary = ttk.LabelFrame(self, text="统计", padding=10)
        summary.pack(fill="x", padx=10, pady=5)

        ttk.Label(summary, text="筛选月份").grid(row=0, column=0, padx=5)
        self.month_var = tk.StringVar()
        ttk.Entry(summary, textvariable=self.month_var, width=12).grid(
            row=0, column=1, padx=5
        )

        ttk.Label(summary, text="筛选类型").grid(row=0, column=2, padx=5)
        self.filter_type_var = tk.StringVar(value="")
        ttk.Combobox(
            summary,
            textvariable=self.filter_type_var,
            values=("", "income", "expense"),
            state="readonly",
            width=12,
        ).grid(row=0, column=3, padx=5)

        ttk.Label(summary, text="筛选分类").grid(row=0, column=4, padx=5)
        self.filter_category_var = tk.StringVar()
        ttk.Entry(summary, textvariable=self.filter_category_var, width=14).grid(
            row=0, column=5, padx=5
        )

        ttk.Button(summary, text="筛选", command=self.refresh).grid(
            row=0, column=6, padx=5
        )
        ttk.Button(summary, text="清除筛选", command=self.clear_filters).grid(
            row=0, column=7, padx=5
        )

        self.summary_var = tk.StringVar(value="")
        ttk.Label(summary, textvariable=self.summary_var).grid(
            row=1, column=0, columnspan=8, pady=(8, 0), sticky="w"
        )

        table_frame = ttk.Frame(self, padding=(10, 5))
        table_frame.pack(fill="both", expand=True)

        columns = ("date", "type", "category", "amount", "note", "id")
        self.tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            selectmode="browse",
        )
        headings = {
            "date": ("日期", 100),
            "type": ("类型", 80),
            "category": ("分类", 100),
            "amount": ("金额", 90),
            "note": ("备注", 220),
            "id": ("记录 ID", 250),
        }
        for column in columns:
            title, width = headings[column]
            self.tree.heading(column, text=title)
            self.tree.column(column, width=width, anchor="w")

        scrollbar = ttk.Scrollbar(
            table_frame, orient="vertical", command=self.tree.yview
        )
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        actions = ttk.Frame(self, padding=(10, 5, 10, 10))
        actions.pack(fill="x")
        ttk.Button(actions, text="刷新", command=self.refresh).pack(
            side="left", padx=5
        )
        ttk.Button(actions, text="删除选中记录", command=self.delete_selected).pack(
            side="right", padx=5
        )

        self.status_var = tk.StringVar(value="")
        ttk.Label(actions, textvariable=self.status_var).pack(side="left", padx=10)

    def clear_filters(self):
        self.month_var.set("")
        self.filter_type_var.set("")
        self.filter_category_var.set("")
        self.refresh()

    def add_record(self):
        record, error = data.add_record(
            date=self.date_var.get().strip(),
            record_type=self.type_var.get(),
            category=self.category_var.get().strip(),
            amount=self.amount_var.get().strip(),
            note=self.note_var.get().strip(),
        )
        if error:
            messagebox.showerror("无法添加", error)
            self.status_var.set(error)
            return

        self.category_var.set("")
        self.amount_var.set("")
        self.note_var.set("")
        self.status_var.set("添加成功")
        self.refresh()

    def delete_selected(self):
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("提示", "请先选择一条记录")
            return

        values = self.tree.item(selection[0], "values")
        record_id = values[5]
        if not messagebox.askyesno("确认删除", "确定删除选中的记录吗？"):
            return

        deleted, error = data.delete_record(record_id)
        if not deleted:
            messagebox.showerror("无法删除", error)
            self.status_var.set(error)
            return

        self.status_var.set("删除成功")
        self.refresh()

    def refresh(self):
        month = self.month_var.get().strip() or None
        record_type = self.filter_type_var.get().strip() or None
        category = self.filter_category_var.get().strip() or None

        if month is not None:
            month_summary, month_error = report.monthly_summary(month)
            if month_error:
                messagebox.showerror("筛选错误", month_error)
                self.month_var.set("")
                month = None
        else:
            month_summary = None

        records = data.query_records(
            month=month,
            record_type=record_type,
            category=category,
        )

        for item in self.tree.get_children():
            self.tree.delete(item)

        for record in records:
            self.tree.insert(
                "",
                "end",
                values=(
                    record.get("date", ""),
                    record.get("type", ""),
                    record.get("category", ""),
                    record.get("amount", ""),
                    record.get("note", ""),
                    record.get("id", ""),
                ),
            )

        total = report.balance(records)
        if month_summary is not None:
            summary_text = (
                "{month} - 收入 {income}，支出 {expense}，结余 {balance}"
            ).format(**month_summary)
        else:
            summary_text = (
                "筛选结果 - 收入 {income}，支出 {expense}，结余 {balance}"
            ).format(**total)
        self.summary_var.set(summary_text)


def main():
    app = LedgerApp()
    app.mainloop()


if __name__ == "__main__":
    main()
