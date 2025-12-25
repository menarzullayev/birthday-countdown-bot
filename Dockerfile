FROM python:3.12-slim

WORKDIR /app

# Install system dependencies (for potential C extensions/timezone)
# libraries like sqlite3 logic might need build-essential if not pure python wrapper
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Set default env
ENV PYTHONUNBUFFERED=1

CMD ["python", "main.py"]
