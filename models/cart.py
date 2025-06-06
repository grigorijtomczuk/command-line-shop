from models.shop_item import ShopItem


class Cart:
    def __init__(self):
        self.items: list[ShopItem] = []

    def add_item(self, item: ShopItem):
        self.items.append(item)

    def remove_item(self, index):
        del self.items[index]

    def calculate_total(self):
        return sum(item.get_total_price() for item in self.items)
