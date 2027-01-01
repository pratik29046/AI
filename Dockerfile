FROM python:3.12-slim
WORKDIR /app
COPY requirements-secure.txt .
RUN pip install --no-cache-dir -r requirements-secure.txt
COPY . .
RUN useradd --create-home app && mkdir -p /data && chown app /data
USER app
ENV ORDER_DB=/data/shop.db DESK_HOST=0.0.0.0 DESK_PUBLIC_PORT=8080 PYTHONUNBUFFERED=1
EXPOSE 8080
HEALTHCHECK CMD python -c "import urllib.request as u; u.urlopen(u.Request('http://127.0.0.1:8080/health'))"
CMD ["python", "desk.py"]
