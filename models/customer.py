from uuid import UUID


class Customer:
    def __init__(self, customer_id, name, cash=0.0, card=0.0, bonuses=0.0):
        self.customer_id: UUID = customer_id
        self.name: str = name
        self.cash: float = cash
        self.card: float = card
        self.bonuses: float = bonuses
