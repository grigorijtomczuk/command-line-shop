class Cart:
    def __init__(self):
        self.items = []

    def add(self, product):
        self.items.append(product)

    def remove_last(self):
        if self.items:
            self.items.pop()

    def total(self):
        return sum(item.get_total_price() for item in self.items)
