class Product:
    def __init__(self, name, price_per_unit, requires_weighing=False, quantity=0):
        self.name = name
        self.price_per_unit = price_per_unit
        self.requires_weighing = requires_weighing
        self.quantity = quantity  # шт или кг
        self.weight = None

    def weigh(self, weight):
        if not self.requires_weighing:
            raise ValueError("This product does not require weighing.")
        self.weight = weight

    def get_total_price(self):
        if self.requires_weighing:
            if self.weight is None:
                raise ValueError("Product must be weighed first.")
            return round(self.price_per_unit * self.weight, 2)
        return self.price_per_unit
