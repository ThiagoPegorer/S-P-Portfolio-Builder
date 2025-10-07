
# PriceProvider interface

class PriceProvider:
    def get_history(self, tickers, start_date, end_date):
        raise NotImplementedError("Implement in subclass")
