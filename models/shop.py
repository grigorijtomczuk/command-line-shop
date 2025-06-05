import json
import os

from models.cart import Cart
from models.customer import Customer
from models.exceptions import InvalidInputError, NotEnoughFundsError, ShopError
from models.transaction import Transaction
from services.factory import payment_factory
from services.utils import load_products, load_services


class ShopModel:
    SESSION_DIR = "data/sessions"

    def __init__(self, customer_name=None):
        import os

        os.makedirs(self.SESSION_DIR, exist_ok=True)
        session_file = None
        if customer_name:
            session_file = os.path.join(self.SESSION_DIR, f"{customer_name}.json")
        if session_file and os.path.exists(session_file):
            self.load_session(session_file)
        else:
            self.customer = Customer(customer_name, cash=100, card=50, bonuses=30)
            self.products = load_products("data/products.json")
            self.services = load_services("data/services.json")
            self.cart = Cart()
        self.transaction = Transaction(self.cart, self.customer)
        self.__session_file = session_file

    def save_session(self):
        cart_items = []
        for item in self.cart.items:
            d = {"name": item.name}
            if hasattr(item, "weight") and item.weight is not None:
                d["weight"] = item.weight
            cart_items.append(d)
        # сохраняем только данные покупателя и корзину
        session = {
            "customer": {
                "name": self.customer.name,
                "cash": self.customer.cash,
                "card": self.customer.card,
                "bonuses": self.customer.bonuses,
            },
            "cart": cart_items,
        }
        with open(self.__session_file, "w", encoding="utf-8") as f:
            json.dump(session, f, ensure_ascii=False, indent=2)

        # сохраняем актуальные остатки товаров и услуг в data/products.json и data/services.json
        import json as _json
        import os

        products_path = os.path.join("data", "products.json")
        services_path = os.path.join("data", "services.json")
        # продукты
        products_data = [
            {
                "item_id": getattr(p, "item_id", None),
                "name": p.name,
                "description": getattr(p, "description", ""),
                "price_per_unit": p.price_per_unit,
                "requires_weighing": getattr(p, "requires_weighing", False),
                "quantity": p.quantity,
            }
            for p in self.products
        ]
        with open(products_path, "w", encoding="utf-8") as f:
            _json.dump(products_data, f, ensure_ascii=False, indent=2)
        # услуги
        services_data = [
            {
                "item_id": getattr(s, "item_id", None),
                "name": s.name,
                "description": getattr(s, "description", ""),
                "cost": getattr(s, "cost", s.price_per_unit),
            }
            for s in self.services
        ]
        with open(services_path, "w", encoding="utf-8") as f:
            _json.dump(services_data, f, ensure_ascii=False, indent=2)

    def load_session(self, path):
        with open(path, "r", encoding="utf-8") as f:
            session = json.load(f)
        self.customer = Customer(
            session["customer"]["name"],
            cash=session["customer"]["cash"],
            card=session["customer"]["card"],
            bonuses=session["customer"]["bonuses"],
        )
        # всегда загружаем актуальные товары и услуги из data/products.json и data/services.json
        self.products = load_products("data/products.json")
        self.services = load_services("data/services.json")
        self.cart = Cart()
        for item in session["cart"]:
            prod = next((p for p in self.products if p.name == item["name"]), None)
            if prod:
                from copy import deepcopy

                prod_copy = deepcopy(prod)
                if getattr(prod_copy, "requires_weighing", False) and "weight" in item:
                    prod_copy.weigh(item["weight"])
                self.cart.add_item(prod_copy)

    def checkout(self, payments):
        if not self.cart.items:
            raise InvalidInputError("Корзина пуста!")
        total = self.cart.calculate_total()
        left = total
        virtual_balance = {
            "cash": self.customer.cash,
            "card": self.customer.card,
            "bonuses": self.customer.bonuses,
        }
        withdrawn = {"cash": 0, "card": 0, "bonuses": 0}
        for payment in payments:
            method = payment["method"]
            amount = payment["amount"]
            if method not in virtual_balance:
                raise InvalidInputError(f"Неизвестный способ оплаты: {method}")
            available = virtual_balance[method] - withdrawn[method]
            if amount <= 0 or amount > available or amount > left:
                raise NotEnoughFundsError(
                    f"Недостаточно средств на {method} или некорректная сумма!"
                )
            withdrawn[method] += amount
            left -= amount

        # бизнес-логика транзакции
        payment_objs = [
            {"method": payment_factory(p["method"]), "amount": p["amount"]}
            for p in payments
        ]
        success = self.transaction.attempt_payment(payment_objs)
        if success:
            self.cart.items.clear()
            return True
        else:
            for payment in payments:
                method = payment["method"]
                amount = payment["amount"]
                setattr(self.customer, method, getattr(self.customer, method) + amount)
            raise NotEnoughFundsError("Ошибка оплаты! Недостаточно средств.")

    def add_service_to_cart(self, idx):
        if idx < 0 or idx >= len(self.services):
            raise InvalidInputError("Некорректный номер услуги")
        service = self.services[idx]
        self.cart.add_item(service)

    def remove_from_cart(self, idx):
        if not self.cart.items:
            raise InvalidInputError("Корзина пуста.")
        if idx < 0 or idx >= len(self.cart.items):
            raise InvalidInputError("Некорректный номер позиции")
        item = self.cart.items[idx]
        for p in self.products:
            if p.name == item.name:
                if getattr(p, "requires_weighing", False):
                    p.quantity += getattr(item, "weight", 0) or 0
                else:
                    p.quantity += 1
        self.cart.remove_item(idx)

    def add_to_cart(self, idx):
        if idx < 0 or idx >= len(self.products):
            raise InvalidInputError("Некорректный номер товара")
        product = self.products[idx]
        if getattr(product, "requires_weighing", False):
            raise InvalidInputError(
                "Для взвешиваемых товаров используйте add_weighted_to_cart"
            )
        if product.quantity < 1:
            raise InvalidInputError(f"Товар {product.name} закончился!")
        self.cart.add_item(product)
        product.quantity -= 1

    def add_weighted_to_cart(self, idx, weight):
        if idx < 0 or idx >= len(self.products):
            raise InvalidInputError("Некорректный номер товара")
        product = self.products[idx]
        if not getattr(product, "requires_weighing", False):
            raise InvalidInputError("Этот товар не требует взвешивания")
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
