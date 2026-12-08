# ==========================================
# Stage 1: Builder (Install dependencies)
# ==========================================
FROM python:3.10 AS builder

WORKDIR /build

COPY requirements.txt .

# Install packages into a specific directory to copy later
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

# ==========================================
# Stage 2: Production (Slim runtime)
# ==========================================
FROM python:3.10-slim

WORKDIR /app

# Install curl for the Docker HEALTHCHECK
RUN apt-get update && apt-get install -y curl && rm -rf /var/lib/apt/lists/*

# Create a non-root user for security
RUN groupadd -r appuser && useradd -r -g appuser appuser

# Copy installed python packages from builder stage
COPY --from=builder /install /usr/local

# Copy necessary application files (API files + Phase 1 src code)
COPY src/ ./src/
COPY main.py schemas.py ./

# Change ownership to non-root user
RUN chown -R appuser:appuser /app

# Switch to non-root user
USER appuser

# Expose the FastAPI port
EXPOSE 8000

# Healthcheck to ensure the API is running
HEALTHCHECK --interval=30s --timeout=5s --start-period=5s --retries=3 \
  CMD curl -f http://localhost:8000/health || exit 1

# Command to run the FastAPI server (Not the predict.py script anymore)
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]