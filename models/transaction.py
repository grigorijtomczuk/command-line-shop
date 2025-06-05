from models.cart import Cart
from models.customer import Customer


class Transaction:
    def __init__(self, cart: Cart, customer: Customer):
        self.cart = cart
        self.customer = customer

    def attempt_payment(self, payments):
        total = self.cart.calculate_total()
        paid = 0
        for method in payments:
            part = min(method["amount"], total - paid)
            if method["method"].pay(part, self.customer):
                paid += part
            if paid >= total:
                return True
        return paid >= total
