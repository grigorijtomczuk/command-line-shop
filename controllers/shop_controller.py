from models.exceptions import InvalidInputError, ShopError
from models.shop import ShopModel
from views.shop_view import ShopView


class ShopController:
    def __init__(self, model: ShopModel, view: ShopView):
        self.model = model
        self.view = view

    def main_menu(self):
        self.view.show_panel("[bold]Главное меню[/bold]", title=None, style="cyan")
        self.view.show_message("[1] Показать товары")
        self.view.show_message("[2] Показать услуги")
        self.view.show_message("[3] Показать корзину")
        self.view.show_message("[4] Показать баланс")
        self.view.show_message("[5] Добавить товар в корзину")
        self.view.show_message("[6] Добавить услугу в корзину")
        self.view.show_message("[7] Удалить товар/услугу из корзины")
        self.view.show_message("[8] Перейти к оплате")
        self.view.show_message("[0] Выйти")
        return self.view.prompt_action(
            "Выберите действие", choices=["1", "2", "3", "4", "5", "6", "7", "8", "0"]
        )

    def run(self):
        while True:
            try:
                action = self.main_menu()
                if action == "1":
                    self.view.show_products(self.model.products)
                elif action == "2":
                    self.view.show_services(self.model.services)
                elif action == "3":
                    self.view.show_cart(
                        self.model.cart.items, self.model.cart.calculate_total()
                    )
                elif action == "4":
                    self.view.show_balance(self.model.customer)
                elif action == "5":
                    self.handle_add_to_cart()
                elif action == "6":
                    self.handle_add_service_to_cart()
                elif action == "7":
                    self.handle_remove_from_cart()
                elif action == "8":
                    self.handle_checkout()
                elif action == "0":
                    self.model.save_session()
                    self.view.show_panel(
                        f"[bold cyan]До свидания, {self.model.customer.name}![/bold cyan]",
                        style="cyan",
                    )
                    break
            except Exception as e:
                self.view.show_error(str(e))

    def handle_add_to_cart(self):
        self.view.show_products(self.model.products)
        try:
            idx = (
                self.view.prompt_int("Введите номер товара для добавления", default=1)
                - 1
            )
            try:
                product = self.model.products[idx]
            except IndexError:
                raise InvalidInputError("Некорректный номер товара")
            if getattr(product, "requires_weighing", False):
                weight = self.view.prompt_int(
                    f"Введите вес для {product.name} (кг, доступно: {product.quantity})",
                    default=1,
                )
                self.model.add_weighted_to_cart(idx, weight)
                self.view.show_message(
                    f"[green]Товар {product.name} ({weight} кг) добавлен в корзину[/green]"
                )
            else:
                self.model.add_to_cart(idx)
                self.view.show_message(
                    f"[green]Товар {product.name} добавлен в корзину[/green]"
                )
        except ShopError as e:
            self.view.show_message(f"[red]{e}[/red]")

    def handle_add_service_to_cart(self):
        self.view.show_services(self.model.services)
        try:
            idx = (
                self.view.prompt_int("Введите номер услуги для добавления", default=1)
                - 1
            )
            self.model.add_service_to_cart(idx)
            self.view.show_message("[green]Услуга добавлена в корзину[/green]")
        except ShopError as e:
            self.view.show_message(f"[red]{e}[/red]")

    def handle_remove_from_cart(self):
        self.view.show_cart(self.model.cart.items, self.model.cart.calculate_total())
        try:
            if not self.model.cart.items:
                raise InvalidInputError("Корзина пуста.")
            idx = (
                self.view.prompt_int("Введите номер позиции для удаления", default=1)
                - 1
            )
            self.model.remove_from_cart(idx)
            self.view.show_message("[green]Позиция удалена из корзины[/green]")
        except ShopError as e:
            self.view.show_message(f"[red]{e}[/red]")

    def handle_checkout(self):
        try:
            if not self.model.cart.items:
                raise InvalidInputError("Корзина пуста.")
            total = self.model.cart.calculate_total()
            self.view.show_panel(
                f"[bold]Сумма к оплате: {total} руб.[/bold]", style="green"
            )
            left = total
            payments = []
            virtual_balance = {
                "cash": self.model.customer.cash,
                "card": self.model.customer.card,
                "bonuses": self.model.customer.bonuses,
            }
            withdrawn = {"cash": 0, "card": 0, "bonuses": 0}
            payment_ui_map = {
                "Наличные": "cash",
                "Карта": "card",
                "Бонусы": "bonuses",
                "Отмена": "cancel",
            }
            payment_choices = list(payment_ui_map.keys())
            while left > 0:
                self.view.show_message(
                    f"[bold yellow]Осталось оплатить: {left} руб.[/bold yellow]"
                )
                ui_method = self.view.prompt_payment_method(
                    f"Способ оплаты (или 'Отмена' для возврата в меню)",
                    choices=payment_choices,
                )
                method = payment_ui_map[ui_method]
                if method == "cancel":
                    self.view.show_message(
                        "[yellow]Оплата отменена. Вы можете изменить корзину.[/yellow]"
                    )
                    return
                available = virtual_balance[method] - withdrawn[method]
                if available <= 0:
                    self.view.show_message(
                        f"[yellow]Недостаточно средств на {ui_method}![/yellow]"
                    )
                    continue
                amount = min(left, available)
                pay = self.view.prompt_payment_amount(
                    f"Сколько оплатить {ui_method}? (доступно: {available} руб., 0 — отмена)",
                    default=amount,
                )
                if pay in ("0", "отмена", "Отмена"):
                    self.view.show_message(
                        "[yellow]Оплата отменена. Вы можете изменить корзину.[/yellow]"
                    )
                    return
                try:
                    pay = float(pay)
                except Exception:
                    self.view.show_message("[red]Некорректный ввод суммы[/red]")
                    continue
                if pay <= 0 or pay > available or pay > left:
                    self.view.show_message(
                        f"[red]Недостаточно средств на {ui_method} или некорректная сумма![/red]"
                    )
                    continue
                withdrawn[method] += pay
                payments.append({"method": method, "amount": pay})
                left -= pay
            try:
                self.model.checkout(payments)
                self.view.show_panel(
                    "[bold green]Покупка успешна![/bold green]", title="Успех"
                )
            except ShopError as e:
                self.view.show_error(str(e))
        except Exception as e:
            self.view.show_error(str(e))
