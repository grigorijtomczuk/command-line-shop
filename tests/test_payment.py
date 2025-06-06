from models.customer import Customer
from models.payment import BonusPayment, CardPayment, CashPayment


def test_cash_payment():
    customer = Customer(customer_id="0", name="Test", cash=100)
    payment = CashPayment()
    assert payment.pay(50, customer)
    assert customer.cash == 50
    assert not payment.pay(100, customer)  # Недостаточно средств


def test_card_payment():
    customer = Customer(customer_id="0", name="Test", card=200)
    payment = CardPayment()
    assert payment.pay(150, customer)
    assert customer.card == 50
    assert not payment.pay(100, customer)


def test_bonus_payment():
    customer = Customer(customer_id="0", name="Test", bonuses=80)
    payment = BonusPayment()
    assert payment.pay(30, customer)
    assert customer.bonuses == 50
    assert not payment.pay(100, customer)
