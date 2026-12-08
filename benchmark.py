
from time import perf_counter
from statistics import median

from src.database import initialize_database
from src.shortener import shorten_url, get_url
from src.cache import LRUCache


ITERATIONS = 10000
ROUNDS = 3


def run_benchmark():

    initialize_database()

    # Create or retrieve a test URL
    result = shorten_url(
        "https://docs.python.org/3/library/collections.html"
    )

    short_code = result["short_code"]

    # Initialize independent benchmark cache
    cache = LRUCache(capacity=1000)

    url_data = get_url(short_code)

    cache.put(short_code, url_data)

    database_times = []
    cache_times = []

    print("\n" + "=" * 50)
    print("       TINYLINK PERFORMANCE BENCHMARK")
    print("=" * 50)

    print(f"Short Code : {short_code}")
    print(f"Iterations : {ITERATIONS:,}")
    print(f"Rounds     : {ROUNDS}")

    # Warm up both lookup methods
    get_url(short_code)
    cache.get(short_code)

    for round_number in range(1, ROUNDS + 1):

        print(f"\nRunning round {round_number}...")

        # SQLite lookup benchmark
        start = perf_counter()

        for _ in range(ITERATIONS):
            get_url(short_code)

        database_time = perf_counter() - start

        database_times.append(database_time)

        # LRU cache lookup benchmark
        start = perf_counter()

        for _ in range(ITERATIONS):
            cache.get(short_code)

        cache_time = perf_counter() - start

        cache_times.append(cache_time)

        print(f"SQLite: {database_time:.6f} seconds")
        print(f"Cache : {cache_time:.6f} seconds")

    # Median execution time
    database_time = median(database_times)
    cache_time = median(cache_times)

    # Average lookup latency
    database_latency = (
        database_time / ITERATIONS * 1000
    )

    cache_latency = (
        cache_time / ITERATIONS * 1000
    )

    speedup = database_time / cache_time

    latency_reduction = (
        (database_time - cache_time)
        / database_time
    ) * 100

    # Display results
    print("\n" + "=" * 50)
    print("              BENCHMARK RESULTS")
    print("=" * 50)

    print(f"SQLite Total Time : {database_time:.6f} s")
    print(f"Cache Total Time  : {cache_time:.6f} s")

    print(f"SQLite Avg Lookup : {database_latency:.6f} ms")
    print(f"Cache Avg Lookup  : {cache_latency:.6f} ms")

    print(f"Lookup Speedup    : {speedup:.2f}x")
    print(f"Latency Reduction : {latency_reduction:.2f}%")

    print("\nCACHE STATISTICS")
    print("-" * 50)

    for key, value in cache.stats().items():

        print(f"{key:<20}: {value}")

    print("=" * 50)


if __name__ == "__main__":

    run_benchmark()

