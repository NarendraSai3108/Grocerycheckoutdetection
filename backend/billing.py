class BillingSystem:

    def __init__(self):
        self.cart = []

    def add_item(self, product, price):

        item = {
            "product": product,
            "price": price
        }

        self.cart.append(item)

    def get_total(self):

        total = 0

        for item in self.cart:
            total += item["price"]

        return total

    def get_cart(self):
        return self.cart

    def clear_cart(self):
        self.cart = []