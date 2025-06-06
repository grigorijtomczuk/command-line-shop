from models.shop_item import ShopItem


class Product(ShopItem):
    def __init__(
        self,
        item_id,
        name,
        description,
        price_per_unit,
        quantity=0,
        requires_weighing=False,
    ):
        super(Product, self).__init__(
            item_id=item_id,
            name=name,
            description=description,
            price_per_unit=price_per_unit,
            quantity=quantity,
        )
        self.requires_weighing = requires_weighing
        self.weight = None

    def __repr__(self):
        return super().__repr__() + f", weight={self.weight}"

    def get_total_price(self):
        if self.requires_weighing:
            return round(self.price_per_unit * self.weight, 2)
        return self.price_per_unit

    def weigh(self, weight):
        if not self.requires_weighing:
            raise ValueError("Этот товар не нужно взвешивать.")
        self.weight = weight
