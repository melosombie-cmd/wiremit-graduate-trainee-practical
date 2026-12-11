# Small official Python image
FROM python:3.12-slim
WORKDIR /srv

# Install packages first so Docker can cache this layer
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app app
COPY database database
COPY init_db.py show_queries.py ./

# Run as a normal user; /data holds the SQLite file
RUN useradd --create-home appuser && mkdir /data && chown appuser /data
USER appuser
ENV DATABASE_PATH=/data/wiremit.db

EXPOSE 8000
# Create the database if missing, then start the web server
CMD ["sh", "-c", "python init_db.py --if-missing && exec gunicorn --bind 0.0.0.0:8000 app.main:app"]
