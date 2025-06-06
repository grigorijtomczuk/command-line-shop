from abc import ABC, abstractmethod


class ShopItem(ABC):
    """Абстрактный класс для товаров и услуг в магазине."""

    def __init__(self, item_id, name, description, price_per_unit, quantity=1):
        self.__item_id = item_id
        self.name = name
        self.description = description
        self.price_per_unit = price_per_unit
        self.quantity = quantity  # шт или кг

    def __repr__(self):
        return f"ShopItem id={self.item_id}, name='{self.name}', price={self.price_per_unit}, quantity={self.quantity}"

    @property
    def item_id(self):
        return self.__item_id

    @abstractmethod
    def get_total_price(self): ...
