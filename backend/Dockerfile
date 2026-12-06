
FROM python:3.10-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Copy dependency list
COPY backend/requirements.txt ./requirements.txt

# Install project dependencies and required web server packages
RUN pip install --no-cache-dir -r requirements.txt \
    && pip install --no-cache-dir \
       fastapi \
       "uvicorn[standard]" \
       python-dotenv \
       psycopg2-binary \
       email-validator

# Copy complete project
COPY . .

# Application port
EXPOSE 8000

# Start FastAPI
CMD ["uvicorn", "backend.app.main:app", "--host", "0.0.0.0", "--port", "8000"]
