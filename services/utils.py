import json

from models.product import Product
from models.service import Service


def load_products(path):
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
        return [Product(**item) for item in data]


def load_services(path):
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
        return [Service(**item) for item in data]
