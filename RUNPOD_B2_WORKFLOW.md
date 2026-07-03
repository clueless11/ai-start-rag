# ai-start-rag RunPod + Backblaze B2 workflow

## What this setup does

GitHub Actions builds the Docker image. RunPod runs the prebuilt image. PostgreSQL runs inside the pod. Because there is no persistent volume, you back up the database dump and PDFs to Backblaze B2 with rclone before shutting down.

Image after GitHub Actions builds:

```text
ghcr.io/clueless11/ai-start-rag:latest
```

## One-time repo steps

Copy these files into your repo:

```text
Dockerfile
.github/workflows/docker-build.yml
.gitattributes
.dockerignore
scripts/run_pipeline.sh
scripts/runpod_entrypoint.sh
scripts/backup_to_b2.sh
scripts/restore_from_b2.sh
```

Commit and push to `main`. GitHub Actions will build and publish the image to GitHub Container Registry.

## RunPod start

Start a pod from:

```text
ghcr.io/clueless11/ai-start-rag:latest
```

Clone your repo if it is not already present:

```bash
git clone https://github.com/clueless11/ai-start-rag.git /workspace/ai-start-rag
cd /workspace/ai-start-rag
```

Set your rclone remote path:

```bash
export B2_REMOTE="B2:ai-start-rag"
export DATABASE_URL="postgresql://postgres:postgres@localhost:5432/ragdb"
```

Restore previous work:

```bash
bash scripts/restore_from_b2.sh
```

Run the pipeline:

```bash
bash scripts/run_pipeline.sh
```

## Before shutting down RunPod

```bash
export B2_REMOTE="B2:ai-start-rag"
cd /workspace/ai-start-rag
bash scripts/backup_to_b2.sh
rclone ls B2:ai-start-rag/db/
```

## Avoiding double downloads

Your current `src/download_pdfs.py` already skips PDFs that exist locally:

```python
if os.path.exists(path):
    continue
```

That means restoring `data/pdfs` from B2 before running the pipeline prevents redownloading already saved PDFs.

## Important note about arXiv size

Do not run the whole `set="cs"` archive unless you really want hundreds of thousands of papers. Prefer a narrower set such as `cs.AI`, `cs.CL`, `cs.LG`, or a date-filtered run.
