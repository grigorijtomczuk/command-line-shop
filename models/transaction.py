from models.cart import Cart
from models.customer import Customer


class Transaction:
    def __init__(self, cart: Cart, customer: Customer):
        self.cart = cart
        self.customer = customer

    def attempt_payment(self, payments):
        """
        payments: список словарей вида {"method": PaymentMethod, "amount": число}
        Теперь поддерживает паттерн Bridge: можно передавать как PaymentMethod, так и Payment.
        """
        from models.payment import Payment, PaymentMethod

        total = self.cart.calculate_total()
        paid = 0
        for method in payments:
            part = min(method["amount"], total - paid)
            pay_obj = method["method"]
            # Поддержка Bridge: если это Payment, вызываем pay, если PaymentMethod — тоже вызываем pay
            if isinstance(pay_obj, Payment):
                success = pay_obj.pay(part, self.customer)
            elif isinstance(pay_obj, PaymentMethod):
                success = pay_obj.pay(part, self.customer)
            else:
                raise TypeError(
                    "method['method'] должен быть Payment или PaymentMethod"
                )
            if success:
                paid += part
            if paid >= total:
                return True
        return paid >= total
