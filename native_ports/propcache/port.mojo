"""Native Mojo cached property store matching propcache.under_cached_property semantics."""


struct PropCache(Movable):
    var store: Dict[String, String]
    var hits: Int
    var misses: Int

    def __init__(out self):
        self.store = {}
        self.hits = 0
        self.misses = 0

    def get_or_compute(mut self, key: String, computed: String) raises -> String:
        if key in self.store:
            self.hits += 1
            return self.store[key]
        self.misses += 1
        self.store[key] = computed
        return computed

    def set(mut self, key: String, value: String):
        self.store[key] = value

    def delete(mut self, key: String) raises -> Bool:
        if key in self.store:
            _ = self.store.pop(key)
            return True
        return False

    def clear(mut self):
        self.store.clear()
