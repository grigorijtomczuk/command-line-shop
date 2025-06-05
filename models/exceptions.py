class ShopError(Exception):
    """Базовое исключение для магазина."""

    pass


class NotEnoughFundsError(ShopError):
    """Недостаточно средств для оплаты."""

    pass


class NotWeighedError(ShopError):
    """Товар не взвешен."""

    pass


class InvalidInputError(ShopError):
    """Некорректный пользовательский ввод."""

    pass
