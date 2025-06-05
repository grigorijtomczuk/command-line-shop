class State:
    def handle(self, shop):
        pass


class SelectingState(State):
    def handle(self, shop):
        shop.show_products()
        choice = input("Выберите товар по номеру (или 'ok' для завершения): ")
        if choice == "ok":
            shop.state = WeighingState()
        else:
            try:
                idx = int(choice) - 1
                product = shop.products[idx]
                if product.requires_weighing:
                    print(f"Товар {product.name} требует взвешивания")
                    shop.to_weigh.append(product)
                else:
                    shop.cart.add_item(product)
            except:
                print("Ошибка выбора")


class WeighingState(State):
    def handle(self, shop):
        for product in shop.to_weigh:
            weight = float(input(f"Введите вес для {product.name}: "))
            product.weigh(weight)
            shop.cart.add_item(product)
        shop.state = PaymentState()


class PaymentState(State):
    def handle(self, shop):
        print("К оплате:", shop.cart.calculate_total())
        payments = []
        while True:
            method = input("Способ оплаты (cash/card/bonus): ")
            amount = float(input("Сумма: "))
            payments.append({"method": shop.create_payment(method), "amount": amount})
            if sum(p["amount"] for p in payments) >= shop.cart.calculate_total():
                break
        success = shop.transaction.attempt_payment(payments)
        if not success:
            print("Недостаточно средств. Удалите товары из корзины.")
            shop.cart.list_items()
            index = int(input("Введите номер товара для удаления: ")) - 1
            shop.cart.remove_item(index)
            shop.state = PaymentState()
        else:
            print("Покупка успешна!")
            shop.state = ExitState()


class ExitState(State):
    def handle(self, shop):
        print("Спасибо за покупку!")
        exit()
