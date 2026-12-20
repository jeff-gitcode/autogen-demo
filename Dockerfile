FROM python:3.11-slim
WORKDIR /code
COPY pyproject.toml ./
RUN pip install --no-cache-dir \
    "fastapi>=0.110,<1" "uvicorn>=0.30,<1" "httpx>=0.27,<1" \
    "pydantic>=2.7,<3" "pydantic-settings>=2.0,<3" \
    "autogen-agentchat==0.7.5" "autogen-ext[openai]==0.7.5" \
    "streamlit>=1.30,<2" "sqlmodel==0.0.51" \
    "opentelemetry-api>=1.20,<2" "opentelemetry-sdk>=1.20,<2" \
    "opentelemetry-exporter-otlp-proto-http>=1.20,<2" "aiosqlite>=0.19,<1"
COPY app ./app
COPY src ./src
COPY dashboard ./dashboard
EXPOSE 8000 8501
CMD ["uvicorn", "src.api.main:app", "--host", "0.0.0.0", "--port", "8000"]
