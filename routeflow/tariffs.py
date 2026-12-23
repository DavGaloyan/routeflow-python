class TariffBook:
    def __init__(self):
        self.rates = {"north": 100, "south": 80}
        self.factors = {"standard": 1, "express": 2}

    def update(self, zone, rate):
        self.rates[zone] = rate

    def calculate(self, zone, weight, service):
        return self.rates[zone] * weight * self.factors[service]
