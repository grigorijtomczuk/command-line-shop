class State:
    def handle(self, shop):
        raise NotImplementedError()


class SelectingState(State):
    def handle(self, shop):
        shop.show_products()
        shop.select_product()
        shop.set_state(WeighingState())


class WeighingState(State):
    def handle(self, shop):
        shop.weigh_items()
        shop.set_state(PayingState())


class PayingState(State):
    def handle(self, shop):
        shop.checkout()
        shop.set_state(None)
