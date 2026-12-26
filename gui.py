"""Оконный интерфейс Finance CLI на стандартном Tkinter."""

from __future__ import annotations

import csv
import json
import sys
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

ROOT = Path(sys.executable).resolve().parent if getattr(sys, "frozen", False) else Path(__file__).resolve().parent
SRC = ROOT / "src"
if SRC.exists() and str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from financecli import FinanceTracker
from financecli.factories import create_category_filter, create_type_filter


def data_directory() -> Path:
    path = ROOT / "data"
    path.mkdir(parents=True, exist_ok=True)
    return path


class FinanceApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Finance CLI — Личные финансы")
        self.geometry("1120x720")
        self.minsize(900, 600)
        self.configure(bg="#f3f5f9")

        self.tracker = FinanceTracker()
        self.visible_transactions: list[dict[str, object]] = []
        self.default_file = data_directory() / "transactions.json"

        self._configure_style()
        self._build_layout()
        self.load_default_data()

    def _configure_style(self) -> None:
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("Treeview", rowheight=30, font=("Segoe UI", 10),
                        background="white", fieldbackground="white")
        style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"))
        style.map("Treeview", background=[("selected", "#dbeafe")],
                  foreground=[("selected", "#172554")])
        style.configure("TButton", font=("Segoe UI", 10), padding=7)
        style.configure("TCombobox", padding=5)

    def _build_layout(self) -> None:
        header = tk.Frame(self, bg="#172554", padx=24, pady=18)
        header.pack(fill="x")
        tk.Label(header, text="FINANCE CLI", bg="#172554", fg="white",
                 font=("Segoe UI", 20, "bold")).pack(side="left")
        tk.Label(header, text="Управление личными финансами", bg="#172554",
                 fg="#cbd5e1", font=("Segoe UI", 10)).pack(side="left", padx=18)

        body = tk.Frame(self, bg="#f3f5f9", padx=20, pady=18)
        body.pack(fill="both", expand=True)

        cards = tk.Frame(body, bg="#f3f5f9")
        cards.pack(fill="x", pady=(0, 16))
        self.balance_value = self._metric_card(cards, "ОБЩИЙ БАЛАНС", "#1d4ed8")
        self.income_value = self._metric_card(cards, "ДОХОДЫ", "#15803d")
        self.expense_value = self._metric_card(cards, "РАСХОДЫ", "#b91c1c")
        self.count_value = self._metric_card(cards, "ОПЕРАЦИЙ", "#475569")

        toolbar = tk.Frame(body, bg="#f3f5f9")
        toolbar.pack(fill="x", pady=(0, 12))
        ttk.Button(toolbar, text="+ Добавить операцию", command=self.add_transaction).pack(side="left")
        ttk.Button(toolbar, text="Удалить выбранную", command=self.delete_selected).pack(side="left", padx=7)
        ttk.Button(toolbar, text="Открыть файл", command=self.open_file).pack(side="left", padx=7)
        ttk.Button(toolbar, text="Сохранить JSON", command=self.save_json).pack(side="left")
        ttk.Button(toolbar, text="Экспорт CSV", command=self.save_csv).pack(side="left", padx=7)

        filters = tk.Frame(body, bg="white", padx=12, pady=10)
        filters.pack(fill="x", pady=(0, 12))
        tk.Label(filters, text="Тип:", bg="white", font=("Segoe UI", 10)).pack(side="left")
        self.type_filter = ttk.Combobox(filters, width=14, state="readonly",
                                        values=("Все", "Доходы", "Расходы"))
        self.type_filter.set("Все")
        self.type_filter.pack(side="left", padx=(6, 16))
        tk.Label(filters, text="Категория:", bg="white",
                 font=("Segoe UI", 10)).pack(side="left")
        self.category_filter = ttk.Combobox(filters, width=20, state="readonly")
        self.category_filter.set("Все")
        self.category_filter.pack(side="left", padx=6)
        ttk.Button(filters, text="Применить", command=self.apply_filters).pack(side="left", padx=8)
        ttk.Button(filters, text="Сбросить", command=self.reset_filters).pack(side="left")

        table_frame = tk.Frame(body, bg="white", padx=8, pady=8)
        table_frame.pack(fill="both", expand=True)
        columns = ("date", "type", "category", "amount", "description")
        self.table = ttk.Treeview(table_frame, columns=columns, show="headings",
                                  selectmode="browse")
        headings = {"date": "Дата", "type": "Тип", "category": "Категория",
                    "amount": "Сумма", "description": "Описание"}
        widths = {"date": 120, "type": 110, "category": 170,
                  "amount": 130, "description": 430}
        for column in columns:
            self.table.heading(column, text=headings[column])
            self.table.column(column, width=widths[column], anchor="w")
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.table.yview)
        self.table.configure(yscrollcommand=scrollbar.set)
        self.table.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        footer = tk.Frame(body, bg="#f3f5f9")
        footer.pack(fill="x", pady=(10, 0))
        self.status = tk.StringVar(value="Готово")
        tk.Label(footer, textvariable=self.status, bg="#f3f5f9",
                 fg="#64748b", font=("Segoe UI", 9)).pack(side="left")
        ttk.Button(footer, text="Обновить статистику", command=self.refresh).pack(side="right")

    def _metric_card(self, parent: tk.Widget, caption: str, accent: str) -> tk.StringVar:
        card = tk.Frame(parent, bg="white", padx=16, pady=12,
                        highlightthickness=1, highlightbackground="#e2e8f0")
        card.pack(side="left", fill="x", expand=True, padx=(0, 10))
        tk.Label(card, text=caption, bg="white", fg="#64748b",
                 font=("Segoe UI", 9, "bold")).pack(anchor="w")
        value = tk.StringVar(value="—")
        tk.Label(card, textvariable=value, bg="white", fg=accent,
                 font=("Segoe UI", 19, "bold")).pack(anchor="w", pady=(5, 0))
        return value

    def load_default_data(self) -> None:
        if self.default_file.exists():
            try:
                self.tracker = FinanceTracker.from_json(self.default_file)
                self.status.set(f"Загружено: {self.default_file}")
            except (OSError, ValueError, json.JSONDecodeError) as exc:
                messagebox.showerror("Ошибка загрузки", str(exc))
        else:
            self.status.set("Файл данных пока не найден. Добавьте первую операцию.")
        self.refresh()

    def refresh(self) -> None:
        stats = self.tracker.stats()
        self.balance_value.set(f'{stats["balance"]:,.2f} ₽'.replace(",", " "))
        self.income_value.set(f'{stats["total_income"]:,.2f} ₽'.replace(",", " "))
        self.expense_value.set(f'{stats["total_expenses"]:,.2f} ₽'.replace(",", " "))
        self.count_value.set(str(stats["transaction_count"]))

        categories = sorted({str(item["category"]) for item in self.tracker})
        current = self.category_filter.get() if hasattr(self, "category_filter") else "Все"
        if hasattr(self, "category_filter"):
            self.category_filter["values"] = ["Все", *categories]
            self.category_filter.set(current if current in ["Все", *categories] else "Все")
        self.apply_filters()

    def apply_filters(self) -> None:
        items = self.tracker.transactions
        selected_type = self.type_filter.get()
        selected_category = self.category_filter.get()
        if selected_type == "Доходы":
            items = [item for item in items if item["type"] == "income"]
        elif selected_type == "Расходы":
            items = [item for item in items if item["type"] == "expense"]
        if selected_category and selected_category != "Все":
            predicate = create_category_filter(selected_category)
            items = [item for item in items if predicate(item)]
        self.visible_transactions = items
        for row in self.table.get_children():
            self.table.delete(row)
        for index, item in enumerate(items):
            kind = "Доход" if item["type"] == "income" else "Расход"
            self.table.insert("", "end", iid=str(index), values=(
                item["date"], kind, item["category"],
                f'{float(item["amount"]):,.2f} ₽'.replace(",", " "),
                item.get("description", ""),
            ))
        self.status.set(f"Показано операций: {len(items)} из {len(self.tracker)}")

    def reset_filters(self) -> None:
        self.type_filter.set("Все")
        self.category_filter.set("Все")
        self.apply_filters()

    def add_transaction(self) -> None:
        dialog = tk.Toplevel(self)
        dialog.title("Новая операция")
        dialog.geometry("430x390")
        dialog.resizable(False, False)
        dialog.transient(self)
        dialog.grab_set()
        dialog.configure(bg="#f8fafc")

        fields: dict[str, tk.StringVar] = {}
        definitions = [
            ("Сумма", "amount", ""),
            ("Категория", "category", ""),
            ("Дата (ГГГГ-ММ-ДД)", "date", ""),
            ("Тип", "type", "Расход"),
            ("Описание", "description", ""),
        ]
        for row, (label, key, default) in enumerate(definitions):
            tk.Label(dialog, text=label, bg="#f8fafc",
                     font=("Segoe UI", 10)).grid(row=row, column=0, sticky="w", padx=18, pady=10)
            variable = tk.StringVar(value=default)
            fields[key] = variable
            if key == "type":
                widget = ttk.Combobox(dialog, textvariable=variable, state="readonly",
                                      values=("Доход", "Расход"), width=27)
            else:
                widget = ttk.Entry(dialog, textvariable=variable, width=30)
            widget.grid(row=row, column=1, padx=18, pady=10)

        def save() -> None:
            try:
                amount = float(fields["amount"].get().replace(",", "."))
                transaction = {
                    "amount": amount,
                    "category": fields["category"].get().strip(),
                    "date": fields["date"].get().strip(),
                    "type": "income" if fields["type"].get() == "Доход" else "expense",
                    "description": fields["description"].get().strip(),
                }
                updated = FinanceTracker([*self.tracker.transactions, transaction])
                self.tracker = updated
                self.refresh()
                dialog.destroy()
                self.status.set("Операция добавлена. Не забудьте сохранить данные.")
            except (ValueError, TypeError) as exc:
                messagebox.showerror("Некорректные данные", str(exc), parent=dialog)

        ttk.Button(dialog, text="Сохранить операцию", command=save).grid(
            row=len(definitions), column=0, columnspan=2, pady=20
        )

    def delete_selected(self) -> None:
        selection = self.table.selection()
        if not selection:
            messagebox.showinfo("Удаление", "Сначала выберите операцию в таблице.")
            return
        index = int(selection[0])
        transaction = self.visible_transactions[index]
        if not messagebox.askyesno("Подтверждение", "Удалить выбранную операцию?"):
            return
        remaining = self.tracker.transactions
        remaining.remove(transaction)
        self.tracker = FinanceTracker(remaining)
        self.refresh()
        self.status.set("Операция удалена. Не забудьте сохранить данные.")

    def open_file(self) -> None:
        filename = filedialog.askopenfilename(
            title="Открыть операции",
            filetypes=(("Файлы JSON и CSV", "*.json *.csv"), ("JSON", "*.json"), ("CSV", "*.csv"))
        )
        if not filename:
            return
        try:
            path = Path(filename)
            loaded = FinanceTracker.from_json(path) if path.suffix.lower() == ".json" else FinanceTracker.from_csv(path)
            self.tracker = loaded
            self.refresh()
            self.status.set(f"Загружено операций: {len(self.tracker)}")
        except (OSError, ValueError, csv.Error, json.JSONDecodeError) as exc:
            messagebox.showerror("Ошибка открытия", str(exc))

    def save_json(self) -> None:
        filename = filedialog.asksaveasfilename(
            title="Сохранить операции",
            defaultextension=".json",
            initialfile="transactions.json",
            filetypes=(("JSON", "*.json"),)
        )
        if not filename:
            return
        try:
            self.tracker.to_json(filename)
            self.status.set(f"Сохранено: {filename}")
        except OSError as exc:
            messagebox.showerror("Ошибка сохранения", str(exc))

    def save_csv(self) -> None:
        filename = filedialog.asksaveasfilename(
            title="Экспортировать операции",
            defaultextension=".csv",
            initialfile="transactions.csv",
            filetypes=(("CSV", "*.csv"),)
        )
        if not filename:
            return
        try:
            self.tracker.to_csv(filename)
            self.status.set(f"Экспортировано: {filename}")
        except OSError as exc:
            messagebox.showerror("Ошибка экспорта", str(exc))


if __name__ == "__main__":
    FinanceApp().mainloop()
