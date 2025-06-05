from models.customer import Customer
from models.shop import Shop
from services.state_machine import SelectingState


def main():
    customer = Customer(cash=50, card=20, bonus=10)
    shop = Shop(customer)
    shop.set_state(SelectingState())


if __name__ == "__main__":
    main()
