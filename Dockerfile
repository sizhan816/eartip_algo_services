FROM python:3.10-slim

# Set working directory
WORKDIR /app

# Install system dependencies for pandas and Excel handling
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements file
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy the application code
COPY fastapi_service_post.py .
COPY run_service.py .

# Create directory for Excel files and copy if available
RUN mkdir -p /app/data
# Note: Excel files should be mounted as volumes or copied in production

# Expose port
EXPOSE 8000

# Set environment variables
ENV PYTHONUNBUFFERED=1

# Run the application
CMD ["python", "run_service.py"]