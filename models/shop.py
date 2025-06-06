import json
import os
from copy import deepcopy
from uuid import uuid4

from models.cart import Cart
from models.customer import Customer
from models.exceptions import InvalidInputError, NotEnoughFundsError, ShopError
from models.product import Product
from models.transaction import Transaction
from services.factory import ConcretePaymentFactory
from services.utils import load_products, load_services


class ShopModel:
    __session_file_path = "data/sessions.json"
    __products_file_path = "data/products.json"
    __services_file_path = "data/services.json"

    def __init__(self, customer_name=None):
        self.products = load_products("data/products.json")
        self.services = load_services("data/services.json")
        try:
            self.load_session(self.__session_file_path, customer_name)
        except FileNotFoundError:
            self.customer = Customer(
                str(uuid4()), customer_name, cash=200.0, card=500.0, bonuses=150.0
            )
            self.cart = Cart()
        self.transaction = Transaction(self.cart, self.customer)

    def save_session(self):
        os.makedirs("data", exist_ok=True)
        cart_items = []
        for item in self.cart.items:
            d = {"name": item.name}
            if hasattr(item, "weight") and item.weight is not None:
                d["weight"] = item.weight
            cart_items.append(d)
        session = {
            "customer": {
                "customer_id": self.customer.customer_id,
                "name": self.customer.name,
                "cash": self.customer.cash,
                "card": self.customer.card,
                "bonuses": self.customer.bonuses,
            },
            "cart": cart_items,
        }
        # Сохраняем сессию в файл
        try:
            with open(self.__session_file_path, "r", encoding="utf-8") as f:
                all_sessions = json.load(f)
            if not isinstance(all_sessions, list):
                all_sessions = []
        except Exception:
            all_sessions = []
        # ищем по customer_id, если есть — обновляем, иначе добавляем
        updated = False
        for i, s in enumerate(all_sessions):
            if s.get("customer", {}).get("customer_id") == self.customer.customer_id:
                all_sessions[i] = session
                updated = True
                break
        if not updated:
            all_sessions.append(session)
        with open(self.__session_file_path, "w", encoding="utf-8") as f:
            json.dump(all_sessions, f, ensure_ascii=False, indent=2)

        # сохраняем актуальные остатки товаров и услуг в data/products.json и data/services.json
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
        with open(self.__products_file_path, "w", encoding="utf-8") as f:
            json.dump(products_data, f, ensure_ascii=False, indent=2)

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
        with open(self.__services_file_path, "w", encoding="utf-8") as f:
            json.dump(services_data, f, ensure_ascii=False, indent=2)

    def load_session(self, path, customer_name):
        try:
            with open(path, "r", encoding="utf-8") as f:
                all_sessions = json.load(f)
            if not isinstance(all_sessions, list):
                all_sessions = []
        except Exception:
            all_sessions = []
        # ищем сессию по имени
        session = None
        for s in all_sessions:
            if s.get("customer", {}).get("name") == customer_name:
                session = s
                break
        if session is None:
            raise FileNotFoundError("Нет подходящей сессии для загрузки")
        self.customer = Customer(
            session["customer"]["customer_id"],
            session["customer"]["name"],
            session["customer"]["cash"],
            session["customer"]["card"],
            session["customer"]["bonuses"],
        )
        self.cart = Cart()
        for item in session["cart"]:
            # Сначала ищем среди товаров
            prod = next((p for p in self.products if p.name == item["name"]), None)
            if prod:
                product_to_add = Product(
                    item_id=prod.item_id,
                    name=prod.name,
                    description=prod.description,
                    price_per_unit=prod.price_per_unit,
                    requires_weighing=prod.requires_weighing,
                    quantity=prod.quantity,
                )
                if product_to_add.requires_weighing:
                    product_to_add.weigh(item.get("weight", 0))
                self.cart.add_item(product_to_add)
                continue
            # Если не найдено среди товаров, ищем среди услуг
            serv = next((s for s in self.services if s.name == item["name"]), None)
            if serv:
                from models.service import Service

                service_to_add = Service(
                    item_id=serv.item_id,
                    name=serv.name,
                    description=serv.description,
                    cost=serv.price_per_unit,
                )
                self.cart.add_item(service_to_add)

    def checkout(self, payments):
        payment_factory = ConcretePaymentFactory()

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
            {
                "method": payment_factory.create_payment(p["method"]),
                "amount": p["amount"],
            }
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
