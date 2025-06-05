class Product:
    def __init__(self, name, price, requires_weighing=False):
        self.name = name
        self.price = price
        self.requires_weighing = requires_weighing
        self.weight = 1  # default weight

    def weigh(self, weight):
        if self.requires_weighing:
            self.weight = weight

    def get_total_price(self):
        return self.price * self.weight
