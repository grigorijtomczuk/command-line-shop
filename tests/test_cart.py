from models.cart import Cart
from models.product import Product
from models.service import Service


def test_cart_total():
    cart = Cart()
    p1 = Product("Тест1", 10)
    p2 = Product("Тест2", 5)
    cart.add_item(p1)
    cart.add_item(p2)
    assert cart.calculate_total() == 15


def test_cart_with_service():
    cart = Cart()
    s1 = Service("Стрижка", 300)
    cart.add_item(s1)
    assert cart.calculate_total() == 300
