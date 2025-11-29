# Task Analyzer

An intelligent task prioritization system that helps maximize productivity by analyzing tasks based on urgency, importance, effort, and dependencies. The system uses sophisticated algorithms to detect circular dependencies and provides optimized task scheduling recommendations.

## Architecture

### Backend (Django REST API)

- **Framework**: Django 5.2.8 with Django REST Framework
- **Database**: SQLite
- **Key Components**:
  - Task model with dependency relationships
  - Priority scoring algorithm with cycle detection
  - RESTful API endpoints for analysis and suggestions
  - CORS support for frontend communication

### Frontend (Vanilla JavaScript)

- **Technology**: Pure HTML, CSS, and JavaScript

## Prerequisites

- Python 3.8+
- pip (Python package manager)
- Modern web browser

## Installation & Setup

### 1. Clone the Repository

```bash
git clone https://github.com/abhirajthakur/task-analyzer
cd task-analyzer
```

### 2. Backend Setup

#### Create Virtual Environment (Recommended)

```bash
cd backend
python -m venv venv

# On Windows
venv\Scripts\activate

# On macOS/Linux
source venv/bin/activate
```

#### Install Dependencies

```bash
pip install -r requirements.txt
```

#### Database Setup

```bash
python manage.py migrate
```

### 3. Frontend Setup

No additional setup required - the frontend uses vanilla JavaScript and can be served directly.

## 🚀 Running the Application

### Start the Backend Server

```bash
cd backend
python manage.py runserver
```

The API will be available at `http://localhost:8000`

### Serve the Frontend

The frontend is static files, so any web server can serve it.

## Usage

### Adding Tasks

1. **Individual Tasks**: Use the form to add tasks one by one
2. **Bulk Import**: Use JSON format to import multiple tasks at once

#### JSON Format Example:

```json
[
  {
    "title": "Complete Project Report",
    "due_date": "2024-01-15",
    "estimated_hours": 4,
    "importance": 8,
    "dependencies": ["Research Data", "Review Guidelines"]
  },
  {
    "title": "Research Data",
    "due_date": "2024-01-10",
    "estimated_hours": 2,
    "importance": 6,
    "dependencies": []
  }
]
```

### Task Fields

- **Title**: Unique task identifier
- **Due Date**: Optional deadline (YYYY-MM-DD format)
- **Estimated Hours**: Time required to complete (integer)
- **Importance**: Priority level from 1-10
- **Dependencies**: List of task titles that must be completed first

### Prioritization Strategies

Choose from four built-in strategies or the system will use Smart Balance by default:

1. **Smart Balance** (Default): `urgency: 40%, importance: 30%, effort: 15%, dependencies: 15%`
2. **Fastest Wins**: `urgency: 20%, importance: 20%, effort: 50%, dependencies: 10%`
3. **High Impact**: `urgency: 20%, importance: 50%, effort: 15%, dependencies: 15%`
4. **Deadline Driven**: `urgency: 60%, importance: 25%, effort: 10%, dependencies: 5%`

## API Endpoints

### POST `/api/tasks/analyze/`

Analyzes and prioritizes a list of tasks.

**Request Body:**

```json
{
  "tasks": [
    /* array of task objects */
  ]
}
```

### GET `/api/tasks/suggest/`

Returns top 3 recommended tasks based on the last analysis.

## Algorithm Explanation

The Task Priority Analyzer uses a sophisticated multi-factor scoring algorithm to determine optimal task ordering. The system evaluates each task across four key dimensions, combining them using weighted averages to produce a final priority score.

**Urgency Scoring** forms the foundation of the algorithm, calculating time pressure based on due dates. Tasks due today receive maximum urgency (score: 10), while tasks due tomorrow get high urgency (score: 8). The algorithm applies exponential decay for future dates, with tasks due in a week scoring 5, and tasks without deadlines receiving a baseline score of 3. This ensures time-sensitive work rises to the top while maintaining flexibility for long-term planning.

**Importance Scoring** directly uses the user-defined 1-10 scale, allowing individuals to inject their domain expertise and strategic priorities into the algorithm. This human input is crucial because automated systems cannot understand business context, personal goals, or stakeholder expectations that influence true task importance.

**Effort Scoring** implements an inverse relationship where lower effort tasks receive higher scores, promoting the "quick wins" philosophy. The algorithm calculates effort scores using the formula `10 / (1 + estimated_hours / 2)`, meaning a 1-hour task scores ~6.7 while an 8-hour task scores ~2.5. This encourages momentum-building through completed tasks while preventing analysis paralysis on large projects.

**Dependency Scoring** analyzes the task network to identify bottleneck tasks that unlock other work. Tasks with many dependents receive higher scores (up to 10 points), ensuring critical path items are prioritized. The system counts how many other tasks depend on each task and scales the impact accordingly.

**Circular Dependency Detection** uses Depth-First Search (DFS) to identify impossible dependency chains where Task A depends on Task B, which depends on Task A. When cycles are detected, all affected tasks receive penalty scores and explanatory warnings, preventing users from creating unworkable schedules.

The **Final Score Calculation** combines these factors using configurable weights: `final_score = (urgency × 0.4) + (importance × 0.3) + (effort × 0.15) + (dependencies × 0.15)`.

## Testing

Run the backend tests:

```bash
cd backend
python manage.py test
```

## Development Time Breakdown

This project was developed with careful attention to both functionality and code quality. Here's an approximate breakdown of time spent on each major component:

- **Django Project Setup & Configuration** (1-2 hours)
  - Initial project structure, settings configuration
  - Database models and migrations

- **Core Algorithm Implementation** (2-3 hours)
  - Priority scoring algorithm with multiple factors
  - Circular dependency detection using DFS
  - Weighted strategy system for different prioritization approaches
  - Edge case handling and algorithm optimization

- **API Development** (1-2 hour)
  - RESTful endpoints for task analysis and suggestions
  - Request/response serializers with validation
  - Error handling and status codes
  - API testing and debugging

- **JavaScript Application Logic** (2-3 hours)
  - API integration and error handling
  - Dynamic DOM manipulation
  - Task management (add, remove, clear)

## Future Improvements

- Support for daily/weekly/monthly recurring task
- Mark tasks as started, in-progress, blocked, completed
- PostgreSQL support for production
- Redis caching for frequently accessed data
- Celery for async task processing
- TypeScript: Add type safety to JavaScript code
- Calendar Sync: Google Calendar, Outlook
