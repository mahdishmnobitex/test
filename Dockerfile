FROM  python:3.12.3-bookworm

LABEL authors="Nobitex/QA"

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

ENV PYTHONUNBUFFERED=1

COPY . .
