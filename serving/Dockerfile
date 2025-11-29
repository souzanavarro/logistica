FROM python:3.11-slim
WORKDIR /app
RUN pip install --no-cache-dir fastapi uvicorn mlflow pandas scikit-learn
COPY server.py ./
EXPOSE 8088
CMD ["uvicorn","server:app","--host","0.0.0.0","--port","8088"]
