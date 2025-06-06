from rich import box
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

# from models.cart import CartItem
from models.product import Product
from models.service import Service
from models.shop_item import ShopItem


class ShopView:
    def __init__(self):
        self.console = Console()

    def prompt_str(self, prompt, default=None):
        from rich.prompt import Prompt

        return Prompt.ask(
            prompt,
            default=default,
            show_default=default is not None,
            case_sensitive=False,
        )

    def prompt_action(self, prompt, choices):
        """Показать меню выбора действия."""
        from rich.prompt import Prompt

        return Prompt.ask(prompt, choices=choices, case_sensitive=False)

    def prompt_int(self, prompt, default=1):
        """Запросить у пользователя целое число."""
        from rich.prompt import IntPrompt

        return IntPrompt.ask(prompt, default=default, case_sensitive=False)

    def prompt_payment_method(self, prompt, choices):
        """Запросить способ оплаты."""
        from rich.prompt import Prompt

        return Prompt.ask(prompt, choices=choices, case_sensitive=False)

    def prompt_payment_amount(self, prompt, default):
        """Запросить сумму оплаты (строка, может быть пустой)."""
        from rich.prompt import Prompt

        return Prompt.ask(prompt, default=str(default), case_sensitive=False)

    def show_products(self, products: list[Product]):
        table = Table(title="Доступные товары", box=box.ROUNDED)
        table.add_column("#", style="cyan", justify="right")
        table.add_column("Название", style="bold")
        table.add_column("Описание", style="dim")
        table.add_column("Тип", style="magenta")
        table.add_column("Цена", style="green")
        table.add_column("Остаток", style="yellow")
        for i, p in enumerate(products):
            table.add_row(
                str(i + 1),
                p.name,
                p.description,
                "Взвешиваемый" if getattr(p, "requires_weighing", False) else "Штучный",
                f"{p.price_per_unit} руб./{'кг' if getattr(p, 'requires_weighing', False) else 'шт'}",
                f"{p.quantity} {'кг' if getattr(p, 'requires_weighing', False) else 'шт'}",
            )
        self.console.print(table)

    def show_cart(self, cart_items: list[ShopItem], total):
        table = Table(title="Корзина", box=box.ROUNDED)
        table.add_column("#", style="cyan", justify="right")
        table.add_column("Название", style="bold")
        table.add_column("Вес", style="dim")
        table.add_column("Цена", style="green")
        for i, item in enumerate(cart_items):
            table.add_row(
                str(i + 1),
                item.name,
                (
                    f"{item.weight} кг"
                    if isinstance(item, Product) and item.requires_weighing
                    else "—"
                ),
                f"{item.get_total_price()} руб.",
            )
        self.console.print(table)
        self.console.print(f"[bold yellow]Итого: {total} руб.[/bold yellow]")

    def show_balance(self, customer):
        self.console.print(
            Panel(
                f"[green]Наличные:[/green] {customer.cash} руб.\n[yellow]Карта:[/yellow] {customer.card} руб.\n[magenta]Бонусы:[/magenta] {customer.bonuses} руб.",
                title="Ваш баланс",
                box=box.ROUNDED,
            )
        )

    def show_services(self, services: list[Service]):
        table = Table(title="Доступные услуги", box=box.ROUNDED)
        table.add_column("#", style="cyan", justify="right")
        table.add_column("Название", style="bold")
        table.add_column("Описание", style="dim")
        table.add_column("Цена", style="green")
        for i, s in enumerate(services):
            table.add_row(str(i + 1), s.name, s.description, f"{s.cost} руб.")
        self.console.print(table)

    def show_message(self, message, style=None):
        if style:
            self.console.print(f"[{style}]{message}[/{style}]")
        else:
            self.console.print(message)

    def show_panel(self, message, title=None, style="none"):
        self.console.print(Panel(message, title=title, style=style))

    def show_error(self, message):
        self.show_panel(message, title="Ошибка", style="red")
