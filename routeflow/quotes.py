from threading import RLock


class QuoteService:
    def __init__(self, tariffs):
        self.tariffs = tariffs
        self._recent = {}
        self._tariff_revision = None
        self._lock = RLock()

    def _drop_stale_cache(self):
        revision = self.tariffs.revision
        if revision != self._tariff_revision:
            self._recent.clear()
            self._tariff_revision = revision

    def quote(self, zone, weight, service):
        with self._lock:
            self.tariffs.validate(zone, weight, service)
            self._drop_stale_cache()
            route = (zone, weight, service)
            if route not in self._recent:
                self._recent[route] = self.tariffs.calculate(zone, weight, service)
            return self._recent[route]

    def refresh(self):
        with self._lock:
            self._recent.clear()
            self._tariff_revision = self.tariffs.revision
