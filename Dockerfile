# Multi-stage Dockerfile for Music Lyrics Processing Pipeline
# Stage 1: Dependencies installation
FROM nvidia/cuda:12.9.1-cudnn-devel-ubuntu24.04

# Set environment variables
ENV DEBIAN_FRONTEND=noninteractive
ENV PYTHONUNBUFFERED=1
ENV UV_COMPILE_BYTECODE=1
ENV UV_LINK_MODE=copy

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    ffmpeg \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/* \
    && rm -rf /tmp/*

# Download the latest installer
ADD https://astral.sh/uv/0.9.11/install.sh /uv-installer.sh

# Run the installer then remove it
RUN sh /uv-installer.sh && rm /uv-installer.sh

# Ensure the installed binary is on the `PATH`
ENV PATH="/root/.local/bin/:$PATH"

# Set work directory
WORKDIR /app

# Copy project files
COPY pyproject.toml .
COPY uv.lock .
COPY .python-version .

# Install Python dependencies using uv
# Note: stable-ts[fw] for CUDA/Linux environment
RUN --mount=type=cache,target=/root/.cache/uv uv sync --locked

COPY . .
