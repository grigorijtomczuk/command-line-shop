import json

from models.product import Product
from models.service import Service


def load_products(path):
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
        return [
            Product(
                item_id=item.get("item_id"),
                name=item["name"],
                description=item.get("description", ""),
                price_per_unit=item["price_per_unit"],
                quantity=item.get("quantity", 1),
                requires_weighing=item.get("requires_weighing", False),
            )
            for item in data
        ]


def load_services(path):
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
        return [
            Service(
                item_id=item.get("item_id"),
                name=item["name"],
                description=item.get("description", ""),
                cost=item["cost"],
            )
            for item in data
        ]
