import json

from models.cart import Cart
from models.product import Product
from services.factory import payment_factory


class Shop:
    def __init__(self, customer):
        self.customer = customer
        self.cart = Cart()
        self.products = self.load_products()
        self.state = None

    def set_state(self, state):
        self.state = state
        if self.state:
            self.state.handle(self)

    def load_products(self):
        with open("data/products.json") as f:
            raw = json.load(f)
            return [
                Product(p["name"], p["price"], p.get("requires_weighing", False))
                for p in raw
            ]

    def show_products(self):
        for i, p in enumerate(self.products):
            print(
                f"{i + 1}. {p.name} - {p.price:.2f} {'(взвешивается)' if p.requires_weighing else ''}"
            )

    def select_product(self):
        index = int(input("Выберите товар по номеру: ")) - 1
        self.cart.add(self.products[index])

    def weigh_items(self):
        for item in self.cart.items:
            if item.requires_weighing:
                weight = float(input(f"Введите вес для {item.name}: "))
                item.weigh(weight)

    def checkout(self):
        print(f"Общая сумма: {self.cart.total():.2f}")
        amount = self.cart.total()
        while amount > 0:
            method = input("Выберите способ оплаты (cash/card/bonus): ")
            payment = payment_factory(method)
            if payment.pay(amount, self.customer):
                print("Оплата прошла успешно!")
                break
            else:
                print("Недостаточно средств. Попробуйте другой метод.")
                if self.cart.items:
                    self.cart.remove_last()
                    print("Последний товар удалён из корзины.")
                    amount = self.cart.total()
        print("Спасибо за покупку!")
