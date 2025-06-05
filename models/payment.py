class PaymentMethod:
    def pay(self, amount, customer):
        raise NotImplementedError()


class CashPayment(PaymentMethod):
    def pay(self, amount, customer):
        if customer.cash >= amount:
            customer.cash -= amount
            return True
        return False


class CardPayment(PaymentMethod):
    def pay(self, amount, customer):
        if customer.card >= amount:
            customer.card -= amount
            return True
        return False


class BonusPayment(PaymentMethod):
    def pay(self, amount, customer):
        if customer.bonus >= amount:
            customer.bonus -= amount
            return True
        return False
