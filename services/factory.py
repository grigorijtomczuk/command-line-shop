from abc import ABC, abstractmethod

from models.payment import BonusPayment, CardPayment, CashPayment, Payment


# Абстрактный класс фабрики
class PaymentFactory(ABC):
    @abstractmethod
    def create_payment(self, method):
        pass


# Конкретная фабрика для создания способов оплаты
class ConcretePaymentFactory(PaymentFactory):
    def create_payment(self, method):
        if method == "cash":
            return Payment(CashPayment())
        elif method == "card":
            return Payment(CardPayment())
        elif method == "bonuses":
            return Payment(BonusPayment())
        else:
            raise ValueError(f"Неизвестный способ оплаты: {method}")
