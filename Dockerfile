FROM python:3.14-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py .
COPY templates templates
COPY static static
ARG APP_VERSION=3.0
ENV APP_VERSION=$APP_VERSION
VOLUME ["/app/data"]
EXPOSE 5000
CMD ["flask", "--app", "app", "run", "--host=0.0.0.0"]
