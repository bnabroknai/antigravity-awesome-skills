import time
import sqlite3
import os
from pathlib import Path
import sys

# Add current directory to sys.path to import search
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import search
import config

# Override DB_PATH for benchmarking
BENCHMARK_DB = Path("benchmark_context.db")
config.DB_PATH = BENCHMARK_DB

def setup_benchmark():
    if BENCHMARK_DB.exists():
        BENCHMARK_DB.unlink()
    search.init_search_db()

def teardown_benchmark():
    if BENCHMARK_DB.exists():
        BENCHMARK_DB.unlink()

def run_benchmark(num_sessions=100, sections_per_session=10):
    sections = {f"section_{i}": "some content " * 10 for i in range(sections_per_session)}

    start_time = time.perf_counter()
    for i in range(num_sessions):
        search.index_session(i, "2023-10-27", sections)
    end_time = time.perf_counter()

    duration = end_time - start_time
    print(f"Indexed {num_sessions} sessions with {sections_per_session} sections each.")
    print(f"Total time: {duration:.4f} seconds")
    print(f"Average time per session: {duration/num_sessions:.4f} seconds")
    return duration

if __name__ == "__main__":
    setup_benchmark()
    try:
        run_benchmark()
    finally:
        teardown_benchmark()
