from models.cart import Cart
from models.customer import Customer
from models.transaction import Transaction
from services.factory import payment_factory
from services.state_machine import SelectingState
from services.utils import load_products, load_services


class Shop:
    def __init__(self):
        self.customer = Customer("Григорий", cash=1000, card=500, bonuses=300)
        self.products = load_products("data/products.json")
        self.services = load_services("data/services.json")
        self.cart = Cart()
        self.to_weigh = []
        self.state = SelectingState()
        self.transaction = Transaction(self.cart, self.customer)

    def show_products(self):
        print("\nДоступные товары:")
        for i, p in enumerate(self.products):
            print(
                f"{i + 1}. {p.name} — {p.price_per_unit} руб./шт"
                + (" (взвешиваемый)" if p.requires_weighing else "")
            )

    def create_payment(self, method):
        return payment_factory(method)

    def run(self):
        while True:
            self.state.handle(self)


if __name__ == "__main__":
    shop = Shop()
    shop.run()
