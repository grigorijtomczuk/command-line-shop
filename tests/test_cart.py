from models.cart import Cart
from models.product import Product


def test_cart_total():
    cart = Cart()
    p1 = Product("Тест1", 10)
    p2 = Product("Тест2", 5)
    cart.add(p1)
    cart.add(p2)
    assert cart.total() == 15
