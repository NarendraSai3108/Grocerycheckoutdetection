import pandas as pd

class ProductDatabase:

    def __init__(self, path="prices.csv"):
        self.data = pd.read_csv(path)

    def get_price(self, product_name):

        result = self.data[self.data["product"] == product_name]

        if len(result) == 0:
            return None

        return int(result["price"].values[0])