import json
import os

from rich import box
from rich.console import Console
from rich.panel import Panel
from rich.prompt import IntPrompt, Prompt
from rich.table import Table

from models.cart import Cart
from models.customer import Customer
from models.exceptions import InvalidInputError, NotEnoughFundsError, ShopError
from models.transaction import Transaction
from services.factory import payment_factory
from services.state_machine import SelectingState
from services.utils import load_products, load_services


class Shop:
    SESSION_PATH = "data/session.json"

    def __init__(self):
        self.console = Console()
        if os.path.exists(self.SESSION_PATH):
            self.load_session()
        else:
            self.customer = Customer("Григорий", cash=100, card=50, bonuses=30)
            self.products = load_products("data/products.json")
            self.services = load_services("data/services.json")
            self.cart = Cart()
        self.transaction = Transaction(self.cart, self.customer)

    def save_session(self):
        # Сохраняем только имена товаров в корзине и их вес (если есть)
        cart_items = []
        for item in self.cart.items:
            d = {"name": item.name}
            if hasattr(item, "weight") and item.weight is not None:
                d["weight"] = item.weight
            cart_items.append(d)
        products_data = [
            {
                "name": p.name,
                "price_per_unit": p.price_per_unit,
                "requires_weighing": p.requires_weighing,
                "quantity": p.quantity,
            }
            for p in self.products
        ]
        session = {
            "customer": {
                "name": self.customer.name,
                "cash": self.customer.cash,
                "card": self.customer.card,
                "bonuses": self.customer.bonuses,
            },
            "products": products_data,
            "cart": cart_items,
        }
        with open(self.SESSION_PATH, "w", encoding="utf-8") as f:
            json.dump(session, f, ensure_ascii=False, indent=2)

    def load_session(self):
        with open(self.SESSION_PATH, "r", encoding="utf-8") as f:
            session = json.load(f)
        self.customer = Customer(
            session["customer"]["name"],
            cash=session["customer"]["cash"],
            card=session["customer"]["card"],
            bonuses=session["customer"]["bonuses"],
        )
        self.products = [
            type("Product", (object,), p)() if "quantity" in p else p
            for p in [dict(p) for p in session["products"]]
        ]
        # Преобразуем в настоящие Product
        from models.product import Product

        self.products = [
            Product(
                **{
                    "name": p.name,
                    "price_per_unit": p.price_per_unit,
                    "requires_weighing": p.requires_weighing,
                    "quantity": p.quantity,
                }
            )
            for p in self.products
        ]
        self.services = load_services("data/services.json")
        self.cart = Cart()
        for item in session["cart"]:
            prod = next((p for p in self.products if p.name == item["name"]), None)
            if prod:
                from copy import deepcopy

                prod_copy = deepcopy(prod)
                if prod_copy.requires_weighing and "weight" in item:
                    prod_copy.weigh(item["weight"])
                self.cart.add_item(prod_copy)

    def show_products(self):
        table = Table(title="Доступные товары", box=box.ROUNDED)
        table.add_column("#", style="cyan", justify="right")
        table.add_column("Название", style="bold")
        table.add_column("Цена", style="green")
        table.add_column("Тип", style="magenta")
        table.add_column("Остаток", style="yellow")
        for i, p in enumerate(self.products):
            table.add_row(
                str(i + 1),
                p.name,
                f"{p.price_per_unit} руб./{'кг' if getattr(p, 'requires_weighing', False) else 'шт'}",
                "Взвешиваемый" if getattr(p, "requires_weighing", False) else "Штучный",
                f"{p.quantity} {'кг' if getattr(p, 'requires_weighing', False) else 'шт'}",
            )
        self.console.print(table)

    def show_cart(self):
        table = Table(title="Корзина", box=box.ROUNDED)
        table.add_column("#", style="cyan", justify="right")
        table.add_column("Название", style="bold")
        table.add_column("Цена", style="green")
        for i, item in enumerate(self.cart.items):
            table.add_row(str(i + 1), item.name, f"{item.get_total_price()} руб.")
        self.console.print(table)
        self.console.print(
            f"[bold yellow]Итого: {self.cart.calculate_total()} руб.[/bold yellow]"
        )

    def show_balance(self):
        self.console.print(
            Panel(
                f"[green]Наличные:[/green] {self.customer.cash} руб.\n[yellow]Карта:[/yellow] {self.customer.card} руб.\n[magenta]Бонусы:[/magenta] {self.customer.bonuses} руб.",
                title="Баланс покупателя",
                box=box.ROUNDED,
            )
        )

    def create_payment(self, method):
        return payment_factory(method)

    def main_menu(self):
        self.console.print(Panel("[bold]Главное меню[/bold]", style="cyan"))
        self.console.print("[1] Показать товары")
        self.console.print("[2] Показать услуги")
        self.console.print("[3] Показать корзину")
        self.console.print("[4] Показать баланс")
        self.console.print("[5] Добавить товар в корзину")
        self.console.print("[6] Добавить услугу в корзину")
        self.console.print("[7] Удалить товар/услугу из корзины")
        self.console.print("[8] Перейти к оплате")
        self.console.print("[0] Выйти")
        return Prompt.ask(
            "Выберите действие",
            choices=["1", "2", "3", "4", "5", "6", "7", "8", "0"],
        )

    def show_services(self):
        table = Table(title="Доступные услуги", box=box.ROUNDED)
        table.add_column("#", style="cyan", justify="right")
        table.add_column("Название", style="bold")
        table.add_column("Цена", style="green")
        for i, s in enumerate(self.services):
            table.add_row(str(i + 1), s.name, f"{s.price} руб.")
        self.console.print(table)

    def add_service_to_cart(self):
        self.show_services()
        try:
            idx = IntPrompt.ask("Введите номер услуги для добавления", default=1) - 1
            if idx < 0 or idx >= len(self.services):
                raise InvalidInputError("Некорректный номер услуги")
            service = self.services[idx]
            self.cart.add_item(service)
            self.console.print(
                f"[green]Услуга {service.name} добавлена в корзину[/green]"
            )
        except ShopError as e:
            self.console.print(f"[red]{e}[/red]")

    def add_to_cart(self):
        self.show_products()
        try:
            idx = IntPrompt.ask("Введите номер товара для добавления", default=1) - 1
            if idx < 0 or idx >= len(self.products):
                raise InvalidInputError("Некорректный номер товара")
            product = self.products[idx]
            if getattr(product, "requires_weighing", False):
                weight = IntPrompt.ask(
                    f"Введите вес для {product.name} (кг, доступно: {product.quantity})",
                    default=1,
                )
                if weight <= 0:
                    raise InvalidInputError("Вес должен быть положительным числом")
                if weight > product.quantity:
                    raise InvalidInputError(
                        f"Недостаточно товара на складе! Осталось: {product.quantity} кг"
                    )
                from copy import deepcopy

                product_copy = deepcopy(product)
                product_copy.weigh(weight)
                self.cart.add_item(product_copy)
                product.quantity -= weight
                self.console.print(
                    f"[green]Товар {product.name} ({weight} кг) добавлен в корзину[/green]"
                )
            else:
                if product.quantity < 1:
                    raise InvalidInputError(f"Товар {product.name} закончился!")
                self.cart.add_item(product)
                product.quantity -= 1
                self.console.print(
                    f"[green]Товар {product.name} добавлен в корзину[/green]"
                )
        except ShopError as e:
            self.console.print(f"[red]{e}[/red]")

    def remove_from_cart(self):
        self.show_cart()
        try:
            if not self.cart.items:
                raise InvalidInputError("Корзина пуста")
            idx = IntPrompt.ask("Введите номер позиции для удаления", default=1) - 1
            if idx < 0 or idx >= len(self.cart.items):
                raise InvalidInputError("Некорректный номер позиции")
            item = self.cart.items[idx]
            # Вернуть остаток на склад
            for p in self.products:
                if p.name == item.name:
                    if getattr(p, "requires_weighing", False):
                        p.quantity += getattr(item, "weight", 0) or 0
                    else:
                        p.quantity += 1
            removed = item.name
            self.cart.remove_item(idx)
            self.console.print(f"[green]Позиция {removed} удалена из корзины[/green]")
        except ShopError as e:
            self.console.print(f"[red]{e}[/red]")

    def checkout(self):
        try:
            if not self.cart.items:
                raise InvalidInputError("Корзина пуста!")
            total = self.cart.calculate_total()
            self.console.print(
                Panel(f"[bold]Сумма к оплате: {total} руб.[/bold]", style="green")
            )
            left = total
            payments = []
            # Для контроля "виртуального" баланса на каждом средстве оплаты в рамках этой оплаты
            virtual_balance = {
                "cash": self.customer.cash,
                "card": self.customer.card,
                "bonuses": self.customer.bonuses,
            }
            withdrawn = {"cash": 0, "card": 0, "bonuses": 0}
            while left > 0:
                self.console.print(
                    f"[bold yellow]Осталось оплатить: {left} руб.[/bold yellow]"
                )
                method = Prompt.ask(
                    f"Способ оплаты (или 'отмена' для возврата в меню)",
                    choices=["cash", "card", "bonuses", "отмена"],
                )
                if method == "отмена":
                    self.console.print(
                        "[yellow]Оплата отменена. Вы можете изменить корзину.[/yellow]"
                    )
                    return
                # Доступный остаток = виртуальный баланс - уже зарезервировано этим методом
                available = virtual_balance[method] - withdrawn[method]
                if available <= 0:
                    self.console.print(
                        f"[yellow]Недостаточно средств на {method}![/yellow]"
                    )
                    continue
                amount = min(left, available)
                pay = Prompt.ask(
                    f"Сколько оплатить {method}? (доступно: {available} руб., 0 — отмена)",
                    default=str(amount),
                )
                if pay in ("0", "отмена"):
                    self.console.print(
                        "[yellow]Оплата отменена. Вы можете изменить корзину.[/yellow]"
                    )
                    return
                try:
                    pay = float(pay)
                except Exception:
                    self.console.print("[red]Некорректный ввод суммы[/red]")
                    continue
                if pay <= 0 or pay > available or pay > left:
                    self.console.print(
                        f"[red]Недостаточно средств на {method} или некорректная сумма![/red]"
                    )
                    continue
                # Не списываем деньги с реального баланса до успешной оплаты, только увеличиваем withdrawn
                withdrawn[method] += pay
                payments.append({"method": self.create_payment(method), "amount": pay})
                left -= pay
            # Если дошли до конца — теперь списываем деньги с реального баланса
            for payment in payments:
                method = payment["method"].method
                amount = payment["amount"]
                setattr(self.customer, method, getattr(self.customer, method) - amount)
            success = self.transaction.attempt_payment(payments)
            if success:
                self.console.print(
                    Panel("[bold green]Покупка успешна![/bold green]", title="Успех")
                )
                self.cart.items.clear()
            else:
                # В случае неуспеха возвращаем деньги (на практике не должно возникать)
                for payment in payments:
                    method = payment["method"].method
                    amount = payment["amount"]
                    setattr(
                        self.customer, method, getattr(self.customer, method) + amount
                    )
                raise NotEnoughFundsError("Ошибка оплаты! Недостаточно средств.")
        except ShopError as e:
            self.console.print(Panel(f"[red]{e}[/red]", title="Ошибка", style="red"))

    def run(self):
        while True:
            try:
                action = self.main_menu()
                if action == "1":
                    self.show_products()
                elif action == "2":
                    self.show_services()
                elif action == "3":
                    self.show_cart()
                elif action == "4":
                    self.show_balance()
                elif action == "5":
                    self.add_to_cart()
                elif action == "6":
                    self.add_service_to_cart()
                elif action == "7":
                    self.remove_from_cart()
                elif action == "8":
                    self.checkout()
                elif action == "0":
                    self.save_session()
                    self.console.print(
                        Panel("[bold cyan]До свидания![/bold cyan]", style="cyan")
                    )
                    break
            except Exception as e:
                self.console.print(
                    Panel(f"[red]Ошибка:[/red] {e}", title="Ошибка", style="red")
                )


if __name__ == "__main__":
    shop = Shop()
    shop.console.print(
        Panel(
            "[bold cyan]Добро пожаловать в магазин CLI![/bold cyan]",
            box=box.DOUBLE,
            title="Магазин",
        )
    )
    shop.run()
