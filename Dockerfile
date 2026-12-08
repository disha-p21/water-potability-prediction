# Hugging Face Spaces (Docker SDK). The model is rebuilt from source at a pinned data
# revision and the build fails if its metrics drift from models/reference_metrics.json.
FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1 \
    HOME=/home/user PATH=/home/user/.local/bin:$PATH
RUN useradd -m -u 1000 user
WORKDIR /home/user/app

COPY --chown=user requirements.txt .
RUN pip install -r requirements.txt

COPY --chown=user . .
USER user
RUN python scripts/fetch_data.py \
 && cd src && python -m wq.train \
 && cd .. && python scripts/verify_build.py

EXPOSE 7860
HEALTHCHECK CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:7860/_stcore/health')"
CMD ["streamlit", "run", "app.py", "--server.port=7860", "--server.address=0.0.0.0"]
