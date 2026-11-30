####   BUILD PHASE  #####
 
FROM python:3.11-slim AS builder
WORKDIR /build
 
COPY requirements.txt .
RUN pip install --upgrade pip \
    && pip install --no-cache-dir -r requirements.txt
 
 
####   RUN PHASE  #####
FROM python:3.11-slim
WORKDIR /app
 
COPY --from=builder /usr/local/lib/python3.11 /usr/local/lib/python3.11
COPY --from=builder /usr/local/bin /usr/local/bin
COPY . /app
 
 
# Solicitudes del módulo de admisiones (JSON). Montar un volumen en /app/data para conservarlas entre despliegues.
ENV ADMISIONES_DATA_PATH=/app/data/admisiones.json

RUN adduser --disabled-password --gecos '' appuser \
    && mkdir -p /app/data \
    && chown -R appuser /app
USER appuser
 
EXPOSE 8050
 
CMD ["python", "app.py"]
# CMD ["gunicorn", "--workers", "4", "--threads", "2", "--bind", "0.0.0.0:8050", "app:server"]