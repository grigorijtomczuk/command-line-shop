from rich import box
from rich.panel import Panel

from controllers.shop_controller import ShopController
from models.shop import ShopModel
from views.shop_view import ShopView


def main():
    model = ShopModel()
    view = ShopView()
    controller = ShopController(model, view)
    view.console.print(
        Panel(
            "[bold cyan]Добро пожаловать в магазин CLI![/bold cyan]",
            box=box.DOUBLE,
            title="Магазин",
        )
    )
    controller.run()


if __name__ == "__main__":
    main()
