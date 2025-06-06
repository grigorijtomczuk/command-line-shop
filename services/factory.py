from abc import ABC, abstractmethod

from models.payment import BonusPayment, CardPayment, CashPayment


# Абстрактный класс фабрики
class PaymentFactory(ABC):
    @abstractmethod
    def create_payment(self, method):
        pass


# Конкретная фабрика для создания способов оплаты
class ConcretePaymentFactory(PaymentFactory):
    def create_payment(self, method):
        if method == "cash":
            return CashPayment()
        elif method == "card":
            return CardPayment()
        elif method == "bonuses":
            return BonusPayment()
        else:
            raise ValueError(f"Неизвестный способ оплаты: {method}")
