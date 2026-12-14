
# TinyLink — URL Shortening & Analytics Platform

![Python](https://img.shields.io/badge/Python-3.11-blue)
![Flask](https://img.shields.io/badge/Backend-Flask-green)
![Streamlit](https://img.shields.io/badge/Frontend-Streamlit-red)
![SQLite](https://img.shields.io/badge/Database-SQLite-blue)
![Testing](https://img.shields.io/badge/Testing-Pytest-orange)

## Overview

TinyLink is a full-stack URL shortening and analytics
platform built using Python, Flask, SQLite and Streamlit.

The application provides SHA-256-based URL shortening,
custom aliases, expiration management, QR code generation,
click tracking and interactive analytics.

A thread-safe LRU cache optimizes in-memory URL retrieval,
while SQLite provides persistent storage and transactional
data management.

## Key Features

- SHA-256-based short URL generation
- Hash collision detection and resolution
- Duplicate URL handling
- Custom short URL aliases
- Configurable URL expiration
- URL activation and deactivation
- HTTP 302 redirection
- Thread-safe LRU caching
- Cache invalidation and eviction
- QR code generation and download
- Click tracking and referral analytics
- Interactive Plotly dashboards
- URL search, filtering and sorting
- CSV report exports
- RESTful API architecture
- Automated testing with Pytest
- Reproducible performance benchmarking

## Technology Stack

| Layer | Technology |
|---|---|
| Programming Language | Python 3.11 |
| Frontend | Streamlit |
| Backend | Flask REST API |
| Database | SQLite |
| Hashing | SHA-256 |
| Caching | OrderedDict, RLock |
| Data Processing | Pandas |
| Visualization | Plotly |
| QR Generation | QRCode, Pillow |
| Testing | Pytest |
| Version Control | Git, GitHub |

## System Architecture

```mermaid
flowchart TD
    A[Streamlit Frontend] <-->|HTTP / JSON| B[Flask REST API]

    B --> C[URL Shortening Engine]
    B --> D[Analytics Engine]
    B --> E[Redirect Handler]

    C --> F[URL Validation]
    C --> G[SHA-256 Hashing]
    C --> H[Collision Handling]

    C --> I[(SQLite Database)]
    D --> I

    E <--> J[Thread-Safe LRU Cache]
    E --> I

    I --> K[URL Mappings]
    I --> L[Click Events]
```

## Performance Benchmark

The benchmark compares repeated SQLite URL lookups
against preloaded in-memory LRU cache lookups.

### Experimental Configuration

- Iterations per round: 10,000
- Number of rounds: 3
- Total measured lookups: 60,000
- Cache capacity: 1,000 entries
- Benchmark timer: time.perf_counter()
- Aggregation method: Median execution time
- Workload: Repeated retrieval of one URL mapping

### Benchmark Results

| Round | SQLite | LRU Cache |
|---|---:|---:|
| 1 | 26.802571 s | 0.006554 s |
| 2 | 26.581140 s | 0.007758 s |
| 3 | 26.378935 s | 0.004606 s |
| Median | 26.581140 s | 0.006554 s |

| Performance Metric | Result |
|---|---:|
| SQLite average lookup latency | 2.658114 ms |
| LRU average lookup latency | 0.000655 ms |
| Isolated lookup speedup | 4,055.90x |
| Lookup latency reduction | 99.98% |
| Warm-cache hit rate | 100% |

### Benchmark Interpretation

The results demonstrate the performance advantage of
in-memory retrieval over repeated SQLite lookups that
include database connection overhead.

The benchmark measures isolated lookup performance,
not end-to-end HTTP redirect latency.

Actual redirect requests still access SQLite for URL
validation, expiration checks and click tracking.

The 100% cache hit rate reflects the controlled,
preloaded single-entry benchmark workload.

## Analytics Dashboard

The analytics module provides:

- Total shortened URLs
- Total click counts
- Average clicks per URL
- Active, disabled and expired links
- Daily click trends
- Hourly click distribution
- Top-performing URLs
- Referral sources
- URL creation trends
- Cache hit and miss statistics
- Cache utilization
- CSV report downloads

## Database Design

```mermaid
erDiagram
    URLS ||--o{ CLICK_EVENTS : records

    URLS {
        integer id PK
        string original_url
        string short_code UK
        datetime created_at
        datetime expires_at
        integer click_count
        boolean is_active
    }

    CLICK_EVENTS {
        integer id PK
        integer url_id FK
        datetime clicked_at
        string referrer
    }
```

The database uses unique constraints, indexes,
foreign keys and transactional operations to maintain
data integrity.

## REST API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | /health | Health check |
| POST | /api/shorten | Create short URL |
| GET | /api/urls | Retrieve all URLs |
| GET | /api/urls/{code} | Retrieve URL details |
| PATCH | /api/urls/{code} | Update URL status |
| DELETE | /api/urls/{code} | Delete URL |
| GET | /{code} | Redirect to original URL |
| GET | /api/analytics | Retrieve analytics |
| GET | /api/cache/stats | Retrieve cache statistics |
| POST | /api/cache/clear | Reset cache |

## Project Structure

```text
TinyLink/
├── .streamlit/
│   └── config.toml
├── src/
│   ├── __init__.py
│   ├── database.py
│   ├── shortener.py
│   ├── validators.py
│   ├── cache.py
│   ├── analytics.py
│   └── api_client.py
├── pages/
│   ├── 1_Manage_URLs.py
│   └── 2_Analytics.py
├── tests/
│   ├── conftest.py
│   ├── test_shortener.py
│   └── test_api.py
├── screenshots/
├── api.py
├── app.py
├── benchmark.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/Karthi0111/tiny-url-service.git
cd tiny-url-service
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Linux or macOS:

```bash
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file using `.env.example`.

```env
BASE_URL=http://localhost:5000
API_URL=http://localhost:5000
```

### 5. Start the Flask backend

```bash
python api.py
```

### 6. Start the Streamlit frontend

Open another terminal, activate the virtual
environment and run:

```bash
python -m streamlit run app.py
```

Frontend: http://localhost:8501

Backend: http://localhost:5000

The SQLite database is initialized automatically.

## Automated Testing

The test suite contains 21 test cases covering:

- URL validation
- URL generation
- Duplicate handling
- Custom aliases
- Hash collision resolution
- URL expiration
- URL activation status
- Click tracking
- Cache retrieval
- LRU eviction
- Cache invalidation
- URL deletion
- REST API functionality
- Analytics aggregation

Run the test suite:

```bash
python -m pytest tests/ -v
```

Tests use temporary SQLite databases for isolation.

## Run Performance Benchmark

```bash
python benchmark.py
```

Results may vary depending on hardware, operating
system and database storage conditions.

## Application Screenshots

### Main Dashboard

![Dashboard](screenshots/dashboard.png)

### URL Generation and QR Code

![URL Generation](screenshots/url_generation.png)

### URL Management

![URL Management](screenshots/manage_urls.png)

### Analytics Dashboard

![Analytics](screenshots/analytics.png)

### Cache Performance

![Cache Performance](screenshots/cache_performance.png)

## Engineering Concepts Demonstrated

- RESTful API design
- Modular software architecture
- Database normalization
- SQL aggregation and indexing
- Transaction management
- Hash-based identifier generation
- Collision resolution
- Data structures and algorithms
- Thread-safe caching
- Cache invalidation
- Data analytics and visualization
- Automated software testing
- Performance measurement

## Current Limitations

- Designed for local development and demonstration.
- Management endpoints do not currently require authentication.
- Cache is process-local and is not shared across workers.
- SQLite may limit scalability under heavy write workloads.
- Deleting URLs also removes associated click history.
- Benchmark results do not represent full HTTP throughput.

## Future Enhancements

- Redis-based distributed caching
- PostgreSQL database integration
- User authentication and authorization
- API rate limiting
- Docker containerization
- CI/CD using GitHub Actions
- Cloud deployment
- Concurrent request and load testing
- Date-range analytics filters

## Author

**Chellaboina Karthikeya Sai**

Computer Science and Engineering

GitHub: https://github.com/Karthi0111
