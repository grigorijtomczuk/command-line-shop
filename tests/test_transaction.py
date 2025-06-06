from models.cart import Cart
from models.customer import Customer
from models.payment import CardPayment, CashPayment
from models.product import Product
from models.transaction import Transaction


def test_transaction_success():
    cart = Cart()
    cart.add_item(
        Product(
            item_id="44444444-4444-4444-4444-444444444444",
            name="Товар",
            description="Тестовый товар",
            price_per_unit=100,
            quantity=1,
            requires_weighing=False,
        )
    )
    customer = Customer(customer_id="0", name="Test", cash=50, card=100)
    transaction = Transaction(cart, customer)
    payments = [
        {"method": CashPayment(), "amount": 50},
        {"method": CardPayment(), "amount": 50},
    ]
    assert transaction.attempt_payment(payments)
    assert customer.cash == 0
    assert customer.card == 50


def test_transaction_fail():
    cart = Cart()
    cart.add_item(
        Product(
            item_id="55555555-5555-5555-5555-555555555555",
            name="Товар",
            description="Тестовый товар",
            price_per_unit=200,
            quantity=1,
            requires_weighing=False,
        )
    )
    customer = Customer(customer_id="0", name="Test", cash=50, card=100)
    transaction = Transaction(cart, customer)
    payments = [
        {"method": CashPayment(), "amount": 50},
        {"method": CardPayment(), "amount": 50},
    ]
    assert not transaction.attempt_payment(payments)
