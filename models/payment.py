class PaymentMethod:
    def pay(self, amount, customer):
        raise NotImplementedError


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
        if customer.bonuses >= amount:
            customer.bonuses -= amount
            return True
        return False


# Реализация паттерна "Мост" (Bridge) для системы оплаты
# Абстракция Payment делегирует выполнение конкретному PaymentMethod


class Payment:
    def __init__(self, payment_method: PaymentMethod):
        self.payment_method = payment_method

    def pay(self, amount, customer):
        return self.payment_method.pay(amount, customer)
