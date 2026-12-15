FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt requirements-backend.txt ./
RUN pip install --no-cache-dir -r requirements.txt -r requirements-backend.txt
COPY crash_lab ./crash_lab
COPY backend ./backend
COPY configs ./configs
COPY dashboard ./dashboard
EXPOSE 8000
CMD ["sh", "-c", "uvicorn backend.app:app --host 0.0.0.0 --port ${PORT:-8000}"]
