#!/bin/bash

# Deployment script for Essay Data API

echo "Starting deployment of Essay Data API..."

# Create data directory if it doesn't exist
if [ ! -d "data" ]; then
    echo "Creating data directory..."
    mkdir -p data
    echo "Please place your Excel files (zhaibian_full_data.xlsx, yanpan_full_data.xlsx, redian_full_data.xlsx) in the data/ directory"
fi

# Check if docker-compose is available
if ! [ -x "$(command -v docker-compose)" ]; then
  echo 'Error: docker-compose is not installed.' >&2
  exit 1
fi

# Build and start the service
echo "Building and starting the service..."
docker-compose up -d --build

# Wait a moment for the service to start
sleep 10

# Check if the service is running
echo "Checking service status..."
if curl -f http://localhost:8000/health > /dev/null 2>&1; then
    echo "Service is running successfully!"
    echo "API is available at http://localhost:8000"
    echo "Health check: http://localhost:8000/health"
else
    echo "Service might not be running properly. Check logs with: docker-compose logs"
fi

echo "Deployment completed."