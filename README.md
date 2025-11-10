# Essay Data API

This is a FastAPI service that loads essay data from Excel files and provides an API to retrieve essay data by ID.

## Features

- Loads data from three Excel files: `zhaibian_full_data.xlsx`, `yanpan_full_data.xlsx`, and `redian_full_data.xlsx`
- Provides a REST API endpoint to retrieve essay data by ID
- Comprehensive error handling
- Health check endpoint

## Requirements

- Python 3.8+
- Dependencies listed in `requirements.txt`

## Setup

1. Install dependencies:

```bash
pip install -r requirements.txt
```

2. Place the required Excel files in the working directory:
   - `zhaibian_full_data.xlsx`
   - `yanpan_full_data.xlsx`
   - `redian_full_data.xlsx`

3. Run the service:

```bash
python run_service.py
```

Or using uvicorn:

```bash
python -m uvicorn fastapi_service_post:app --host 0.0.0.0 --port 8000
```

## API Endpoints

### POST `/get_sample_essay_by_id`

Retrieves essay data by its ID using a POST request.

**Request Body:**
```json
{
  "essay_id": 200000
}
```

**Response:**
```json
{
  "success": true,
  "data": {
    "id": 200000,
    "DI": null,
    "title": "string",
    "content": "string"
  },
  "error": null
}
```

### GET `/`

Root endpoint that confirms the API is running.

### GET `/health`

Health check endpoint that returns server status.

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2023-01-01T00:00:00.000000",
  "data_loaded": true,
  "records_count": 100
}
```

## Error Handling

The API returns appropriate error messages when:
- Requested essay ID is not found
- Data files are missing or corrupted
- Internal server errors occur

## Configuration

The service runs on `0.0.0.0:8000` by default. You can modify these values in the `fastapi_service_post.py` file.

## Docker Deployment

The service can also be deployed using Docker:

1. Make sure you have Docker and Docker Compose installed
2. Place the Excel files in a `data` directory
3. Run:

```bash
docker-compose up -d
```

The API will be available at `http://localhost:8000`.

See `DOCKER-README.md` for detailed Docker deployment instructions.