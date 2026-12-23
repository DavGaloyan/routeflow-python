from threading import RLock
from types import MappingProxyType


def _require_positive_int(value, field):
    if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
        raise ValueError(f"{field} must be a positive integer")


class TariffBook:
    def __init__(self):
        self._rates = {"north": 100, "south": 80, "west": 120}
        self._factors = {"standard": 1, "express": 2, "cargo": 3}
        self._revision = 0
        self._lock = RLock()

    @property
    def rates(self):
        return MappingProxyType(self._rates)

    @property
    def factors(self):
        return MappingProxyType(self._factors)

    @property
    def revision(self):
        with self._lock:
            return self._revision

    def update(self, zone, rate):
        with self._lock:
            if not isinstance(zone, str) or zone not in self._rates:
                raise ValueError(f"unknown zone: {zone!r}")
            _require_positive_int(rate, "rate")
            if self._rates[zone] != rate:
                self._rates[zone] = rate
                self._revision += 1

    def update_factor(self, service, factor):
        with self._lock:
            if not isinstance(service, str) or service not in self._factors:
                raise ValueError(f"unknown service: {service!r}")
            _require_positive_int(factor, "factor")
            if self._factors[service] != factor:
                self._factors[service] = factor
                self._revision += 1

    def validate(self, zone, weight, service):
        with self._lock:
            if not isinstance(zone, str) or zone not in self._rates:
                raise ValueError(f"unknown zone: {zone!r}")
            if not isinstance(service, str) or service not in self._factors:
                raise ValueError(f"unknown service: {service!r}")
            _require_positive_int(weight, "weight")

    def calculate(self, zone, weight, service):
        with self._lock:
            self.validate(zone, weight, service)
            return self._rates[zone] * weight * self._factors[service]
