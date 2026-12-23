FROM python:3.14-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py .
COPY templates templates
COPY static static
VOLUME ["/app/data"]
EXPOSE 5000
CMD ["flask", "--app", "app", "run", "--host=0.0.0.0"]
