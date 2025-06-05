from rich import box
from rich.panel import Panel

from controllers.shop_controller import ShopController
from models.shop import ShopModel
from views.shop_view import ShopView


def main():
    view = ShopView()
    name = view.prompt_str("Введите имя покупателя", default="Покупатель")
    model = ShopModel(customer_name=name)
    controller = ShopController(model, view)
    view.console.print(
        Panel(
            f"[bold cyan]Добро пожаловать в наш CLI-магазин, {name}![/bold cyan]",
            box=box.DOUBLE,
            title="Магазин",
        )
    )
    controller.run()


if __name__ == "__main__":
    main()
