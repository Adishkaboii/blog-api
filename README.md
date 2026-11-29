
# Blog API

REST API for a blog application built with Django and Django REST Framework.

## Project Overview

The project provides a blog management system with a custom user model, posts, categories, tags, and comments.

Homework 2 adds a database seed command and a customized Django Unfold administration interface.

Homework 3 adds 50 Django ORM queries, including aggregation,
annotations, subqueries and query optimization.

Homework 4 introduces to REST API endpoints, JWT authentication,
REDIS caching and email notifications using Celery.

## Technologies

- Python 3.13
- Django 6.1
- Django REST Framework
- Simple JWT
- Django Unfold
- Faker
- Redis
- Celery
- SQLite for local development
- PostgreSQL for production

## Entity-Relationship Diagram

![Blog API ERD](docs/erd.png)

## Installation

1. Clone the repository:

   ```bash
   git clone https://github.com/Adishkaboii/blog-api.git
   cd blog-api
   ```

2. Create and activate a virtual environment:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. Install dependencies:

   ```bash
   pip install -r requirements/dev.txt
   ```

4. Configure the required environment variables.

Create a file named `.env` inside the `settings/` directory.

For local development, use the following example:

```env
BLOG_SECRET_KEY=replace-with-your-own-secret-key
BLOG_DEBUG=True
BLOG_ALLOWED_HOSTS=127.0.0.1,localhost

BLOG_DB_NAME=blog
BLOG_DB_USER=postgres
BLOG_DB_PASSWORD=
BLOG_DB_HOST=localhost
BLOG_DB_PORT=5432
BLOG_ENV_ID=local
BLOG_REDIS_URL=redis://localhost:6379/0
```

Generate a secure Django secret key instead of using the placeholder.

The local development configuration uses SQLite if configured in `settings/env/local.py`. PostgreSQL connection variables are available for environments that use PostgreSQL.

**Security:** Do not commit the actual `settings/.env` file to GitHub.

5. Apply migrations:

   ```bash
   python manage.py migrate
   ```

6. Create a superuser:

   ```bash
   python manage.py createsuperuser
   ```

7. Start the development server:

   ```bash
   python manage.py runserver
   ```

Open the admin panel at:

http://127.0.0.1:8000/admin/

## Database Seed Command

The project includes a custom Django management command that generates sample blog data using Faker.

Run the command with default values:

```bash
python manage.py seed
```

By default, it creates:

- 20 users
- 100 posts
- 500 comments
- 8 categories
- 20 tags

### Custom Counts

You can specify the number of users, posts, and comments:

```bash
python manage.py seed --users 10 --posts 50 --comments 200
```

### Clear Existing Data

To delete existing blog data and generate new sample records:

```bash
python manage.py seed --clear
```

**Warning:** The `--clear` option deletes existing posts, comments, categories, tags, and all non-superuser accounts. Superusers are preserved.

Use this option only in a development or test database.

### Seed Features

- Unique user emails and post slugs
- Passwords stored as hashes
- Approximately 70% published posts and 30% drafts
- Optional post categories
- Up to five tags per post
- Comments attached only to published posts during generation
- Bulk creation for users, posts, and comments
- Validation of negative arguments
- Atomic database transaction
- Execution time and creation summary

Categories and tags are reused when the command runs again without `--clear`.

## Django Unfold Admin

The administration interface uses Django Unfold.

### Dashboard

The dashboard displays:

- Total users, posts, comments, and categories
- Published and draft post statistics
- Posts by category
- Top five authors by post count
- Sidebar navigation with a draft post counter

### Posts

- Colored publication statuses
- Comment counts
- Search and advanced filters
- Bulk publish and draft actions
- Row actions for individual posts
- Tabbed editing form
- Inline comment management

### Users

- Search by email and name
- Active, staff, and superuser filters
- Post counts
- Bulk activation and deactivation
- Permission management
- Tabbed editing form

### Categories and Tags

- Automatic slug suggestions
- Search by name
- Post counts with sorting

### Comments

- Search by text, author, or post
- Filters by date and post
- Autocomplete for related objects
- Short comment previews

## Admin Screenshots

### Dashboard

![Dashboard](docs/dashboard.png)

### Posts and Filters

![Posts Filters](docs/post-filter.png)

### Post Editing

![Post Editing](docs/edit-post.png)

### Post Publishing

![Post Publishing](docs/button.png)

### Users

![Users](docs/users.png)

## Development Checks

Run the following commands to check the project:

```bash
ruff check .
python manage.py check
python manage.py makemigrations --check --dry-run
```


## Django ORM Queries — Homework 3

This project includes 50 Django ORM queries covering filtering,
relationships, aggregation, annotations, database updates,
query optimization, subqueries, and EXISTS expressions.

### Setup

```bash
python manage.py migrate
python manage.py seed
```

### Run all read-only queries

```bash
python manage.py queries
```

This runs queries 1–39 and 45–50.
Write queries 40–44 are skipped by default.

### Run a specific query

```bash
python manage.py queries --number 29
```

### Display generated SQL

```bash
python manage.py queries --number 29 --sql
```

### Run a write query

```bash
python manage.py queries --number 41
```

Warning: Queries 40–44 can modify database records.
Create a database backup before running them.

### Query optimization

- Read-only queries use one SQL query, except queries 46–47.
- Query 45 uses select_related().
- Queries 46–47 use prefetch_related().
- Queries 48–50 use Subquery, OuterRef, and Exists.
- Bulk operations avoid calling save() in loops.

### Code locations

- apps/blog/queries.py - ORM query functions.
- apps/blog/management/commands/queries.py - CLI command.
- apps/blog/management/commands/seed.py - sample data generator.

## REST API — Homework 4

The project provides a REST API with JWT authentication, blog endpoints, Redis caching, and asynchronous email notifications.

## API

Base URL: `http://127.0.0.1:8000`

All API endpoints use URLs without trailing slashes.

### Authentication Endpoints

| Method | Endpoint | Access | Description |
|---|---|---|---|
| POST | `/api/auths/v1/users/register` | Public | Register a new user |
| POST | `/api/auths/v1/users/login` | Public | Log in and receive JWT tokens |
| POST | `/api/auths/v1/token/refresh` | Public | Refresh the access token |
| GET | `/api/auths/v1/users/me` | Authenticated | Get the current user profile |
| PATCH | `/api/auths/v1/users/me` | Authenticated | Update first and last name |

### Blog Endpoints

| Method | Endpoint | Access | Description |
|---|---|---|---|
| GET | `/api/blog/v1/categories` | Public | List categories |
| GET | `/api/blog/v1/tags` | Public | List tags |
| GET | `/api/blog/v1/posts` | Public | List published posts |
| POST | `/api/blog/v1/posts` | Authenticated | Create a post |
| GET | `/api/blog/v1/posts/{id}` | Public / Draft author | Retrieve a post |
| PATCH | `/api/blog/v1/posts/{id}` | Author | Update a post |
| DELETE | `/api/blog/v1/posts/{id}` | Author or staff | Delete a post |
| GET | `/api/blog/v1/posts/{id}/comments` | Public | List comments |
| POST | `/api/blog/v1/posts/{id}/comments` | Authenticated | Create a comment |

Draft posts are accessible only to their authors. Comments are available only for published posts.

### JWT Authentication

Register a user using `POST /api/auths/v1/users/register`:

```json
{
    "email": "student@example.com",
    "first_name": "Test",
    "last_name": "Student",
    "password": "ExamplePassword123!"
}
```

Log in using `POST /api/auths/v1/users/login`:

```json
{
    "email": "student@example.com",
    "password": "ExamplePassword123!"
}
```

The response body contains the user profile. JWT tokens are returned in the response headers:

- `X-Access-Token`: valid for 15 minutes.
- `X-Refresh-Token`: valid for 1 day.

For authenticated requests, include the access token:

```http
Authorization: Bearer <access_token>
```

To refresh an expired access token, send a POST request to `/api/auths/v1/token/refresh`:

```json
{
    "refresh": "<refresh_token>"
}
```

The new access token is returned in the `X-Access-Token` response header.

### Pagination and Filtering

Published posts are ordered from newest to oldest, with 10 posts per page.

Examples:

```text
GET /api/blog/v1/posts?page=2
GET /api/blog/v1/posts?category=backend-development
```

Categories and tags are ordered alphabetically. Comments are ordered from oldest to newest.

Post and comment queries use optimized database relationships to avoid N+1 queries.

### HTTP Status Codes

| Code | Description |
|---|---|
| 200 | Successful retrieval or update |
| 201 | Resource created |
| 204 | Resource deleted |
| 400 | Invalid request data |
| 401 | Missing or invalid authentication |
| 403 | Permission denied |
| 404 | Resource not found or inaccessible draft |

## Redis and Celery

### Start Redis

On macOS:

```bash
brew install redis
brew services start redis
redis-cli ping
```

Alternatively, using Docker:

```bash
docker run -d --name blog-redis -p 6379:6379 redis:7
docker exec blog-redis redis-cli ping
```

The expected response is `PONG`.

Add the Redis URL to `settings/.env`:

```env
BLOG_REDIS_URL=redis://localhost:6379/0
```

### Redis Caching

Category and tag lists are cached for 10 minutes.

- The first request retrieves data from the database and stores it in Redis.
- Subsequent requests retrieve cached data without SQL queries.
- Cached data expires automatically.

Inspect cache keys and their remaining lifetime:

```bash
redis-cli KEYS "*"
redis-cli TTL ":1:categories"
redis-cli TTL ":1:tags"
```

To manually invalidate the cache:

```bash
redis-cli DEL ":1:categories" ":1:tags"
```

### Celery Worker

With Redis running, activate the virtual environment and start the worker in a separate terminal:

```bash
celery -A settings worker --loglevel=info
```

On Windows, use:

```bash
celery -A settings worker --loglevel=info --pool=solo
```

When a user comments on a published post, the API saves the comment and queues an asynchronous email notification using Celery.

The notification includes:

- The post title.
- The comment author's first and last name.
- The comment body.

Users do not receive notifications when commenting on their own posts.

The local environment uses the console email backend. Emails are printed in the Celery worker terminal instead of being sent to real email addresses.

### Running the Complete Project

With Redis running and the environment variables configured, execute:

```bash
python manage.py migrate
python manage.py seed
python manage.py runserver
```

In a second terminal, activate the same virtual environment and execute:

```bash
celery -A settings worker --loglevel=info
```

### Postman Collection

Import the collection from:

`docs/blog-api.postman_collection.json`

The collection contains all 14 API requests for testing authentication, categories, tags, posts, and comments.