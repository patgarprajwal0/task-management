# Task Management API

A simple REST API for managing tasks, built with Flask. This project includes comprehensive unit and integration tests, and is configured to run on Azure Pipelines.

## Features

- Create, read, update, and delete tasks
- Filter tasks by status
- Get task statistics
- Comprehensive test coverage
- CI/CD ready with Azure Pipelines

## Project Structure

```
.
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── azure-pipelines.yml   # Azure Pipeline configuration
├── tests/
│   ├── __init__.py
│   ├── test_unit.py      # Unit tests
│   └── test_integration.py # Integration tests
└── README.md
```

## Setup Instructions

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)

### Installation

1. Clone the repository:
```bash
git clone <your-repo-url>
cd new-pipeline
```

2. Create a virtual environment (recommended):
```bash
python -m venv venv

# On Windows:
venv\Scripts\activate

# On Linux/Mac:
source venv/bin/activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

## Running the Application

Start the Flask development server:

```bash
python app.py
```

The API will be available at `http://localhost:5000`

## API Endpoints

### Health Check
- `GET /` - Returns API status and version

### Tasks
- `GET /api/tasks` - Get all tasks (optional query: `?status=pending|in_progress|completed`)
- `GET /api/tasks/<id>` - Get a specific task by ID
- `POST /api/tasks` - Create a new task
  ```json
  {
    "title": "Task title",
    "description": "Task description",
    "status": "pending"  // optional: pending, in_progress, completed
  }
  ```
- `PUT /api/tasks/<id>` - Update a task
- `DELETE /api/tasks/<id>` - Delete a task

### Statistics
- `GET /api/tasks/stats` - Get task statistics (total, pending, in_progress, completed)

## Running Tests

### Run all tests:
```bash
python -m pytest tests/ -v
```

### Run unit tests only:
```bash
python -m pytest tests/test_unit.py -v
```

### Run integration tests only:
```bash
python -m pytest tests/test_integration.py -v
```

### Run with coverage:
```bash
python -m pytest tests/ -v --cov=app --cov-report=term-missing
```

### Run using unittest (alternative):
```bash
python -m unittest discover tests
```

## Azure Pipeline Setup

1. Push this repository to GitHub
2. In Azure DevOps:
   - Create a new project
   - Go to Pipelines → New Pipeline
   - Connect to GitHub and select this repository
   - Azure DevOps will automatically detect the `azure-pipelines.yml` file
   - Review and run the pipeline

The pipeline will:
- Run unit tests
- Run integration tests
- Run all tests with coverage
- Publish test results and coverage reports

## Example Usage

### Create a task:
```bash
curl -X POST http://localhost:5000/api/tasks \
  -H "Content-Type: application/json" \
  -d '{"title": "Complete project", "description": "Finish the CI/CD setup"}'
```

### Get all tasks:
```bash
curl http://localhost:5000/api/tasks
```

### Update a task:
```bash
curl -X PUT http://localhost:5000/api/tasks/1 \
  -H "Content-Type: application/json" \
  -d '{"status": "completed"}'
```

### Get statistics:
```bash
curl http://localhost:5000/api/tasks/stats
```

## Testing

This project includes:
- **Unit Tests**: Test individual components (Task model, routes)
- **Integration Tests**: Test complete workflows and interactions

All tests are designed to pass and provide good coverage of the application functionality.

## License

This project is open source and available for use.

