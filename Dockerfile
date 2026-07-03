FROM nvidia/cuda:12.4.1-runtime-ubuntu22.04

ENV DEBIAN_FRONTEND=noninteractive \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    HF_HOME=/workspace/data/models/huggingface \
    DATABASE_URL=postgresql://postgres:postgres@localhost:5432/ragdb

# Ubuntu 22.04 ships PostgreSQL 14. Install server + dev headers so pgvector can be built once in the image.
RUN apt-get update && apt-get install -y --no-install-recommends \
    python3 python3-pip python3-venv \
    git curl wget unzip ca-certificates build-essential \
    postgresql postgresql-contrib postgresql-server-dev-14 postgresql-client \
    rclone dos2unix \
    && rm -rf /var/lib/apt/lists/*

# Install pgvector into the image so RunPod does not have to compile it every time.
RUN git clone --depth 1 https://github.com/pgvector/pgvector.git /tmp/pgvector \
    && cd /tmp/pgvector \
    && make \
    && make install \
    && rm -rf /tmp/pgvector

RUN python3 -m pip install --upgrade pip \
    && python3 -m pip install \
    psycopg[binary] \
    requests \
    beautifulsoup4 \
    lxml \
    sickle \
    pymupdf \
    sentence-transformers \
    tqdm \
    python-dotenv \
    openreview-py

WORKDIR /app/ai-start-rag
COPY . /app/ai-start-rag

COPY scripts/runpod_entrypoint.sh /usr/local/bin/runpod_entrypoint.sh
RUN dos2unix scripts/*.sh /usr/local/bin/runpod_entrypoint.sh \
    && chmod +x scripts/*.sh /usr/local/bin/runpod_entrypoint.sh

ENTRYPOINT ["/usr/local/bin/runpod_entrypoint.sh"]
CMD ["sleep", "infinity"]