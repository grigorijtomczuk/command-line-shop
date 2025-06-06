from models.cart import Cart
from models.customer import Customer


class Transaction:
    def __init__(self, cart: Cart, customer: Customer):
        self.cart = cart
        self.customer = customer

    def attempt_payment(self, payments):
        """
        payments: список словарей вида {"method": PaymentMethod, "amount": число}
        Поддерживает паттерн Bridge: можно передавать как PaymentMethod, так и Payment.
        """
        from models.payment import Payment

        total = self.cart.calculate_total()
        paid = 0
        for method in payments:
            part = min(method["amount"], total - paid)
            pay_obj: Payment = method["method"]
            success = pay_obj.pay(part, self.customer)
            if success:
                paid += part
            if paid >= total:
                return True
        return paid >= total
