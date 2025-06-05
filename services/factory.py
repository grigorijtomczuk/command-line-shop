from models.payment import BonusPayment, CardPayment, CashPayment


def payment_factory(method):
    if method == "cash":
        return CashPayment()
    elif method == "card":
        return CardPayment()
    elif method == "bonuses":
        return BonusPayment()
    else:
        raise ValueError("Unknown payment method")
