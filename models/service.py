from models.shop_item import ShopItem


class Service(ShopItem):
    def __init__(self, item_id, name, description, cost):
        super(Service, self).__init__(
            item_id=item_id,
            name=name,
            description=description,
            price_per_unit=cost,
            quantity=1,
        )

    @property
    def cost(self):
        return self.price_per_unit

    def get_total_price(self):
        return self.cost
