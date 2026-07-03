FROM nvidia/cuda:12.4.1-runtime-ubuntu22.04

ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update && apt-get install -y \
    python3 python3-pip python3-venv \
    git curl wget unzip ca-certificates \
    postgresql-client rclone \
    && rm -rf /var/lib/apt/lists/*

RUN pip3 install --upgrade pip

RUN pip3 install \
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

WORKDIR /workspace
