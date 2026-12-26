FROM python:3.12-alpine
WORKDIR /app
COPY aurora_slice aurora_slice
COPY aurora_contracts aurora_contracts
COPY deploy/model_standin.py .
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
