# Pinned capture environment. Reproducibility is the whole point: font rendering,
# Chromium version, and locale must be constant across runs or P4 change-detection
# is meaningless. Pin the digest in CI once you have one.
FROM mcr.microsoft.com/playwright/python:v1.49.1-noble

ENV PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    TZ=America/New_York \
    LANG=en_US.UTF-8 \
    LC_ALL=en_US.UTF-8

# Fonts: install a fixed set so text rendering is identical run-to-run.
RUN apt-get update && apt-get install -y --no-install-recommends \
        fonts-liberation fonts-dejavu-core fontconfig locales tzdata \
    && sed -i '/en_US.UTF-8/s/^# //' /etc/locale.gen && locale-gen \
    && ln -snf /usr/share/zoneinfo/$TZ /etc/localtime && echo $TZ > /etc/timezone \
    && fc-cache -f \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
# Chromium ships with the base image; this is a no-op safety net pinned to the same version.
RUN playwright install chromium

COPY . .
RUN pip install --no-cache-dir -e .

# Default: verify run (SKIMS homepage). Override with `docker run ... --full`.
ENTRYPOINT ["python", "-m", "competitor_capture"]
