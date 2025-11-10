# Docker Deployment for Essay Data API

This guide explains how to deploy the Essay Data API using Docker.

## Prerequisites

- Docker Engine installed
- Docker Compose installed
- Excel files: `zhaibian_full_data.xlsx`, `yanpan_full_data.xlsx`, and `redian_full_data.xlsx`

## Setup

1. Place your Excel files in a `data` directory in the same location as this README:
   ```
   project/
   ├── Dockerfile
   ├── docker-compose.yml
   ├── fastapi_service_post.py
   ├── run_service.py
   ├── requirements.txt
   └── data/
       ├── zhaibian_full_data.xlsx
       ├── yanpan_full_data.xlsx
       └── redian_full_data.xlsx
   ```

2. Build and run the service using Docker Compose:

```bash
docker-compose up -d
```

3. The API will be available at `http://localhost:8000`

## Alternative: Build and run manually

```bash
# Build the image
docker build -t essay-data-api .

# Run the container (with data directory mounted)
docker run -d -p 8000:8000 -v $(pwd)/data:/app/data essay-data-api
```

## API Endpoints

### POST `/get_sample_essay_by_id`
Retrieves essay data by its ID.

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
    "title": "string",
    "content": "string"
  },
  "error": null
}
```

### GET `/health`
Health check endpoint.

## Configuration

- The service runs on port 8000 inside the container
- Port 8000 is mapped to port 8000 on the host
- Excel files are expected in the `/app/data` directory inside the container
- The data directory from your host is mounted to `/app/data` inside the container

## Notes

- The application loads Excel files at startup, so ensure they're available in the mounted data directory
- The container will automatically restart unless stopped manually
- The health check ensures the service is running properly