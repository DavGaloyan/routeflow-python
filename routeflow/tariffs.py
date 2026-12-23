class TariffBook:
    def __init__(self):
        self.rates = {"north": 100, "south": 80}
        self.factors = {"standard": 1, "express": 2}
        self._revision = 0

    @property
    def revision(self):
        return self._revision

    def update(self, zone, rate):
        if self.rates.get(zone) != rate:
            self.rates[zone] = rate
            self._revision += 1

    def calculate(self, zone, weight, service):
        return self.rates[zone] * weight * self.factors[service]
