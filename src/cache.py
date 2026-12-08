
from collections import OrderedDict
from threading import RLock


class LRUCache:

    def __init__(self, capacity=1000):

        if capacity <= 0:
            raise ValueError("Capacity must be positive")

        self.capacity = capacity
        self.cache = OrderedDict()

        self.hits = 0
        self.misses = 0
        self.evictions = 0

        self.lock = RLock()

    # Retrieve cached value
    def get(self, key):

        with self.lock:

            if key not in self.cache:

                self.misses += 1

                return None

            self.hits += 1

            self.cache.move_to_end(key)

            return self.cache[key].copy()

    # Insert or update cached value
    def put(self, key, value):

        with self.lock:

            if key in self.cache:

                self.cache.move_to_end(key)

            self.cache[key] = value.copy()

            if len(self.cache) > self.capacity:

                self.cache.popitem(last=False)

                self.evictions += 1

    # Remove a specific cached URL
    def invalidate(self, key):

        with self.lock:

            self.cache.pop(key, None)

    # Clear cache and statistics
    def clear(self):

        with self.lock:

            self.cache.clear()

            self.hits = 0
            self.misses = 0
            self.evictions = 0

    # Retrieve cache performance
    def stats(self):

        with self.lock:

            total = self.hits + self.misses

            hit_rate = (
                self.hits / total * 100
                if total > 0 else 0
            )

            return {
                "capacity": self.capacity,
                "size": len(self.cache),
                "hits": self.hits,
                "misses": self.misses,
                "evictions": self.evictions,
                "total_requests": total,
                "hit_rate": round(hit_rate, 2)
            }


# Global cache instance
url_cache = LRUCache(capacity=1000)
