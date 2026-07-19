FROM python:3.11-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

COPY requirements.txt requirements-agent.txt ./
RUN pip install --no-cache-dir -r requirements.txt -r requirements-agent.txt

COPY app ./app
COPY data ./data
COPY ui ./ui

EXPOSE 8080 8501

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8080"]
