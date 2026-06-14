FROM python:3.11-slim

WORKDIR /app

RUN pip install httpx python-wordpress-xmlrpc requests

COPY scripts/ scripts/
COPY blog/ blog/
COPY youtube/ youtube/
COPY digital-products/ digital-products/
COPY config/ config/

RUN mkdir -p output

CMD ["python", "scripts/orchestrator.py"]
