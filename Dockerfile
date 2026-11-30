FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    TZ=Asia/Tehran

RUN apt-get update \
    && apt-get install -y --no-install-recommends git ffmpeg mediainfo tzdata \
    && rm -rf /var/lib/apt/lists/*

RUN useradd --create-home --uid 1000 haikx
WORKDIR /home/haikx/app

COPY requirements ./requirements
COPY requirements.txt ./
RUN pip install -r requirements/base.txt -r requirements/database.txt \
    && (pip install -r requirements/optional.txt || true)

COPY --chown=haikx:haikx . .
USER haikx

CMD ["python", "-m", "haikx"]
