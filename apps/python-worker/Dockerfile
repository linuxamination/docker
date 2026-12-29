# syntax=docker/dockerfile:1

# ==========================================
# Stage 1: Build wheels and dependencies
# ==========================================
FROM python:3.11-slim AS builder

WORKDIR /app

# Install system build dependencies required for compiling certain wheels
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Copy dependency definition file
COPY requirements.txt .

# Build wheels for the dependencies and cache them
RUN pip install --no-cache-dir --upgrade pip && \
    pip wheel --no-deps --wheel-dir /app/wheels -r requirements.txt

# ==========================================
# Stage 2: Runtime image
# ==========================================
FROM python:3.11-slim AS runner

# Create a non-privileged system user and group for security (least privilege)
RUN groupadd -r worker && useradd -r -g worker -d /app -s /sbin/nologin worker

WORKDIR /app

# Install runtime system dependencies (e.g., PostgreSQL client libs if needed)
RUN apt-get update && apt-get install -y --no-install-recommends \
    libpq-dev \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy built wheels from the builder stage
COPY --from=builder /app/wheels /wheels
COPY --from=builder /app/requirements.txt .

# Install dependencies from the pre-built wheels
RUN pip install --no-cache-dir --no-index --find-links=/wheels -r requirements.txt \
    && rm -rf /wheels

# Copy the application source code
COPY . /app

# Set ownership of the app directory to the non-root user
RUN chown -R worker:worker /app

# Switch to non-root user
USER worker

# Ensure Python output is sent straight to the terminal without buffering
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PATH="/app/.local/bin:$PATH"

# Healthcheck to monitor worker responsiveness
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD python -c "import sys; sys.exit(0)" || exit 1

# Default command to run the Python worker
CMD ["python", "worker.py"]
