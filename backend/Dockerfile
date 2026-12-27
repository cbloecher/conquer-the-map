FROM python:3.13-slim
COPY --from=ghcr.io/astral-sh/uv:0.8 /uv /usr/local/bin/uv
WORKDIR /ctm/backend
COPY backend/pyproject.toml backend/uv.lock ./
RUN uv sync --frozen
COPY backend ./
COPY scenarios ../scenarios
ENV PATH="/ctm/backend/.venv/bin:$PATH"
CMD ["uvicorn","app.main:app","--host","0.0.0.0"]
