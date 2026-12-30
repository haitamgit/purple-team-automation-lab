FROM python:3.12.13-slim
WORKDIR /app
COPY app.py base.py ./
RUN mkdir -p /data && chown 10001:10001 /data
USER 10001:10001
ENV PORT=8101 BIND_ADDRESS=0.0.0.0 PYTHONUNBUFFERED=1
ENV LAB_DB=/data/runs.sqlite3
EXPOSE 8101
HEALTHCHECK --interval=30s --timeout=3s CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8101/health', timeout=2).close()"]
CMD ["python", "app.py"]
