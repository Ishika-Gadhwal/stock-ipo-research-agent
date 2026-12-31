FROM python:3.12-slim
WORKDIR /app
COPY . .
RUN pip install --no-cache-dir . google-cloud-storage google-cloud-bigquery
ENV PYTHONUNBUFFERED=1 CREWAI_TRACING_ENABLED=false
CMD ["python", "-m", "stock_ipo_research_agent.main"]