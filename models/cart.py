class Cart:
    def __init__(self):
        self.items = []

    def add_item(self, item):
        self.items.append(item)

    def remove_item(self, index):
        del self.items[index]

    def calculate_total(self):
        return sum(item.get_total_price() for item in self.items)
