from models.cart import Cart
from models.product import Product
from models.service import Service


def test_cart_total():
    cart = Cart()
    p1 = Product(
        item_id="11111111-1111-1111-1111-111111111111",
        name="Тест1",
        description="Тестовый продукт 1",
        price_per_unit=10,
        quantity=1,
        requires_weighing=False,
    )
    p2 = Product(
        item_id="22222222-2222-2222-2222-222222222222",
        name="Тест2",
        description="Тестовый продукт 2",
        price_per_unit=5,
        quantity=1,
        requires_weighing=False,
    )
    cart.add_item(p1)
    cart.add_item(p2)
    assert cart.calculate_total() == 15


def test_cart_with_service():
    cart = Cart()
    s1 = Service(
        item_id="33333333-3333-3333-3333-333333333333",
        name="Стрижка",
        description="Мужская стрижка",
        cost=300,
    )
    cart.add_item(s1)
    assert cart.calculate_total() == 300
