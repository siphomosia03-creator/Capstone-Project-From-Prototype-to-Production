# ==========================================
# Stage 1: Builder (Install dependencies)
# ==========================================
FROM python:3.10 AS builder

WORKDIR /build

# Install build dependencies if needed (e.g., gcc for C extensions)
# RUN apt-get update && apt-get install -y --no-install-recommends gcc

COPY requirements.txt .

# Install packages into a specific directory to copy later
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

# ==========================================
# Stage 2: Production (Slim runtime)
# ==========================================
FROM python:3.10-slim

WORKDIR /app

# Create a non-root user for security
RUN groupadd -r appuser && useradd -r -g appuser appuser

# Copy installed python packages from builder stage
COPY --from=builder /install /usr/local

# Copy necessary application files
COPY src/ ./src/
# If you had a pre-trained model, you would copy it here:
# COPY models/ ./models/

# Change ownership to non-root user
RUN chown -R appuser:appuser /app

# Switch to non-root user
USER appuser

# Healthcheck to ensure the container is running (optional but good practice)
HEALTHCHECK --interval=30s --timeout=30s --start-period=5s --retries=3 \
  CMD python -c "import sys; sys.exit(0)" || exit 1

# Default command runs the prediction script, which will auto-train if model is missing
CMD ["python", "src/predict.py"]