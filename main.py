from rich import box
from rich.console import Console
from rich.panel import Panel
from rich.prompt import IntPrompt, Prompt
from rich.table import Table

from models.cart import Cart
from models.customer import Customer
from models.exceptions import (
    InvalidInputError,
    NotEnoughFundsError,
    NotWeighedError,
    ShopError,
)
from models.transaction import Transaction
from services.factory import payment_factory
from services.state_machine import SelectingState
from services.utils import load_products, load_services


class Shop:
    def __init__(self):
        self.console = Console()
        self.customer = Customer("Григорий", cash=1000, card=500, bonuses=300)
        self.products = load_products("data/products.json")
        self.services = load_services("data/services.json")
        self.cart = Cart()
        self.to_weigh = []
        self.state = SelectingState()
        self.transaction = Transaction(self.cart, self.customer)

    def show_products(self):
        table = Table(title="Доступные товары", box=box.ROUNDED)
        table.add_column("#", style="cyan", justify="right")
        table.add_column("Название", style="bold")
        table.add_column("Цена", style="green")
        table.add_column("Тип", style="magenta")
        for i, p in enumerate(self.products):
            table.add_row(
                str(i + 1),
                p.name,
                f"{p.price_per_unit} руб./шт",
                "Взвешиваемый" if getattr(p, "requires_weighing", False) else "Штучный",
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
        self.console.print("[8] Взвесить товары в корзине")
        self.console.print("[9] Перейти к оплате")
        self.console.print("[0] Выйти")
        return Prompt.ask(
            "Выберите действие",
            choices=["1", "2", "3", "4", "5", "6", "7", "8", "9", "0"],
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
                    f"Введите вес для {product.name} (кг)", default=1
                )
                if weight <= 0:
                    raise InvalidInputError("Вес должен быть положительным числом")
                from copy import deepcopy

                product_copy = deepcopy(product)
                product_copy.weigh(weight)
                self.cart.add_item(product_copy)
                self.console.print(
                    f"[green]Товар {product.name} ({weight} кг) добавлен в корзину[/green]"
                )
            else:
                self.cart.add_item(product)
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
            removed = self.cart.items[idx].name
            self.cart.remove_item(idx)
            self.console.print(f"[green]Позиция {removed} удалена из корзины[/green]")
        except ShopError as e:
            self.console.print(f"[red]{e}[/red]")

    def weigh_items(self):
        try:
            for item in self.cart.items:
                if (
                    getattr(item, "requires_weighing", False)
                    and getattr(item, "weight", None) is None
                ):
                    weight = IntPrompt.ask(
                        f"Введите вес для {item.name} (кг)", default=1
                    )
                    if weight <= 0:
                        raise InvalidInputError("Вес должен быть положительным числом")
                    item.weigh(weight)
                    self.console.print(
                        f"[green]Вес для {item.name} установлен: {weight} кг[/green]"
                    )
            self.console.print("[cyan]Все товары взвешены[/cyan]")
        except ShopError as e:
            self.console.print(f"[red]{e}[/red]")

    def checkout(self):
        try:
            if not self.cart.items:
                raise InvalidInputError("Корзина пуста!")
            # Проверка на взвешивание
            for item in self.cart.items:
                if (
                    getattr(item, "requires_weighing", False)
                    and getattr(item, "weight", None) is None
                ):
                    raise NotWeighedError(f"Товар {item.name} не взвешен!")
            total = self.cart.calculate_total()
            self.console.print(
                Panel(f"[bold]Сумма к оплате: {total} руб.[/bold]", style="green")
            )
            left = total
            payments = []
            while left > 0:
                method = Prompt.ask(
                    "Способ оплаты", choices=["cash", "card", "bonuses"]
                )
                max_amount = getattr(self.customer, method)
                amount = min(left, max_amount)
                if amount == 0:
                    self.console.print(
                        f"[yellow]Недостаточно средств на {method}![/yellow]"
                    )
                    continue
                pay = IntPrompt.ask(
                    f"Сколько оплатить {method}? (максимум {amount})", default=amount
                )
                if pay < 0 or pay > amount:
                    raise InvalidInputError("Некорректная сумма")
                payments.append({"method": self.create_payment(method), "amount": pay})
                left -= pay
            success = self.transaction.attempt_payment(payments)
            if success:
                self.console.print(
                    Panel("[bold green]Покупка успешна![/bold green]", title="Успех")
                )
                self.cart.items.clear()
            else:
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
                    self.weigh_items()
                elif action == "9":
                    self.checkout()
                elif action == "0":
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
