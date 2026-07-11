FROM mcr.microsoft.com/playwright/python:v1.49.1-noble
WORKDIR /app
COPY pyproject.toml README.md ./
COPY src ./src
RUN pip install --no-cache-dir .
USER pwuser
EXPOSE 8080
CMD ["uvicorn", "robust_scraper.api:app", "--host", "0.0.0.0", "--port", "8080"]

