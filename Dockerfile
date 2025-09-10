# CAT CHAT v3.0 Production Docker Image
FROM python:3.9-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    && rm -rf /var/lib/apt/lists/*

# Copy backend requirements and install Python dependencies
COPY backend/requirements.txt ./backend/
RUN pip install --no-cache-dir -r backend/requirements.txt

# Copy backend application
COPY backend/ ./backend/

# Copy frontend built files
COPY frontend/dist/ ./backend/static/

# Create necessary directories
RUN mkdir -p /app/backend/data /app/backend/logs

# Create environment template
COPY backend/.env.template ./backend/.env

# Expose port
EXPOSE 5000

# Set environment variables
ENV FLASK_APP=backend/app_production_safe.py
ENV FLASK_ENV=production
ENV HOST=0.0.0.0
ENV PORT=5000

# Health check
HEALTHCHECK --interval=30s --timeout=30s --start-period=10s --retries=3 \
    CMD curl -f http://localhost:5000/api/health || exit 1

# Switch to backend directory
WORKDIR /app/backend

# Run the application
CMD ["python", "app_production_safe.py"]
