class Customer:
    def __init__(self, customer_id, name, cash=0.0, card=0.0, bonuses=0.0):
        self.customer_id = customer_id
        self.name = name
        self.cash = cash
        self.card = card
        self.bonuses = bonuses
