# Analytics API - Senior Backend Developer Assessment

A Django REST API application for blog analytics with dynamic filtering, time-series aggregation, and optimized query performance.

## Features

- **API #1**: `/analytics/blog-views/` - Groups blogs and views by country or user
- **API #2**: `/analytics/top/` - Returns Top 10 entities (users, countries, or blogs) by total views
- **API #3**: `/analytics/performance/` - Time-series performance analysis with growth/decline metrics

All endpoints support:
- Dynamic multi-table filtering using `and`, `or`, `not`, and `eq` operators
- Time range filtering (month, week, year, day)
- Optimized queries to prevent N+1 problems
- Consistent `x`, `y`, `z` output structure

## Installation Steps

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)

### Setup

1. **Clone the repository** (or navigate to the project directory):
   ```bash
   cd analytics_project
   ```

2. **Create and activate virtual environment**:
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Run migrations**:
   ```bash
   python manage.py migrate
   ```

5. **Create a superuser** (optional, for admin access):
   ```bash
   python manage.py createsuperuser
   ```

6. **Load sample data** (optional, for testing):
   ```bash
   python manage.py create_sample_data --users 20 --blogs 50 --views 500
   ```

7. **Run the development server**:
   ```bash
   python manage.py runserver
   ```

The API will be available at `http://127.0.0.1:8000/`

## API Endpoints

### 1. Blog Views Analytics
**Endpoint**: `GET /analytics/blog-views/`

**Parameters**:
- `object_type` (required): `country` or `user`
- `range` (required): `month`, `week`, or `year`
- `filters` (optional): JSON string for dynamic filtering

**Example Request**:
```bash
GET /analytics/blog-views/?object_type=country&range=month&filters={"eq":{"user__country__name":"United States"}}
```

**Response**:
```json
{
  "data": [
    {
      "x": "United States",
      "y": 15,
      "z": 1250
    },
    {
      "x": "Canada",
      "y": 8,
      "z": 450
    }
  ]
}
```
Where:
- `x`: Grouping key (country name or username)
- `y`: Number of blogs
- `z`: Total views

### 2. Top Analytics
**Endpoint**: `GET /analytics/top/`

**Parameters**:
- `top` (required): `user`, `country`, or `blog`
- `range` (optional): `month`, `week`, `year`, or `day`
- `filters` (optional): JSON string for dynamic filtering

**Example Request**:
```bash
GET /analytics/top/?top=user&range=month
```

**Response**:
```json
{
  "data": [
    {
      "x": "user1",
      "y": 250,
      "z": 1
    },
    {
      "x": "user2",
      "y": 180,
      "z": 2
    }
  ]
}
```
Where:
- `x`: Entity name (username, country name, or blog title)
- `y`: Total views
- `z`: Entity ID

### 3. Performance Analytics
**Endpoint**: `GET /analytics/performance/`

**Parameters**:
- `compare` (required): `month`, `week`, `day`, or `year`
- `user_id` (optional): Filter by specific user ID
- `filters` (optional): JSON string for dynamic filtering

**Example Request**:
```bash
GET /analytics/performance/?compare=month&user_id=1
```

**Response**:
```json
{
  "data": [
    {
      "x": "2024-01 (5 blogs)",
      "y": 120,
      "z": 15.5
    },
    {
      "x": "2024-02 (8 blogs)",
      "y": 150,
      "z": 25.0
    }
  ]
}
```
Where:
- `x`: Period label with number of blogs created
- `y`: Views during the period
- `z`: Growth/decline percentage vs previous period

## Filter Syntax

Filters support nested logical operators:

```json
{
  "and": [
    {"eq": {"user__country__name": "United States"}},
    {"or": [
      {"eq": {"blog__created_at__gte": "2024-01-01"}},
      {"eq": {"blog__created_at__lte": "2024-12-31"}}
    ]}
  ]
}
```

**Operators**:
- `eq`: Equality check (supports Django field lookups like `__gte`, `__lte`, `__contains`)
- `and`: Logical AND
- `or`: Logical OR
- `not`: Logical NOT

**Field Lookups**: Use Django's double underscore notation (e.g., `user__country__name`, `blog__created_at__gte`)

## Project Structure

```
analytics_project/
├── config/              # Django project settings
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── core/                # Core models (User, Country, Blog, BlogView)
│   ├── models.py
│   ├── admin.py
│   └── management/
│       └── commands/
│           └── create_sample_data.py
├── analytics/           # Analytics API endpoints
│   ├── views.py
│   ├── urls.py
│   ├── filter_parser.py
│   ├── utils.py
│   └── tests.py
├── requirements.txt
└── README.md
```

## Testing

Run tests:
```bash
python manage.py test
```

Run specific test class:
```bash
python manage.py test analytics.tests.BlogViewsAnalyticsTest
```

## Assumptions Made

Since some specifications were not fully detailed, the following assumptions were made:

1. **Data Model**: Standard blog analytics structure with User, Country, Blog, and BlogView models
2. **Filter Syntax**: JSON-based filter structure with `and`, `or`, `not`, and `eq` operators
3. **Time Range**: Single period type (month/week/year) with relative time filtering
4. **Response Format**: JSON with `data` array containing objects with `x`, `y`, `z` fields
5. **Authentication**: Not implemented (can be added if required)
6. **Database**: SQLite for development (can be switched to PostgreSQL/MySQL for production)

## Performance Optimizations

- Used `select_related()` and `prefetch_related()` to prevent N+1 queries
- Added database indexes on frequently queried fields
- Efficient aggregation using Django ORM's `annotate()` and `values()`
- Time-based filtering using Django's date truncation functions

## Admin Interface

Access the Django admin at `http://127.0.0.1:8000/admin/` to:
- View and manage Users, Countries, Blogs, and BlogViews
- Create test data manually
- Monitor database content

## License

This project is created for assessment purposes.


