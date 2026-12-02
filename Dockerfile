# trip-agent: the deterministic build steps (map, web, bundle, validate, compare, art post/qc) without
# installing osmnx / geopandas / GDAL on your machine. Research and hotel picking stay outside the
# container: they need your own logged-in browser.
#
#   docker build -t trip-agent .                 # map + web + validate
#   docker build -t trip-agent:qa --target qa .  # also browser QA (Node + Playwright + Chromium)
#   docker run --rm -v "$PWD/trips:/app/trips" trip-agent build trips/<slug>

FROM python:3.12-slim AS base
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PIP_NO_CACHE_DIR=1 MPLCONFIGDIR=/app/.cache/mpl
COPY requirements.txt pyproject.toml README.md ./
COPY tripkit ./tripkit
RUN pip install -e . && mkdir -p "$MPLCONFIGDIR"
COPY . .
ENTRYPOINT ["./bin/trip"]
CMD ["--help"]

FROM base AS qa
RUN apt-get update && apt-get install -y --no-install-recommends nodejs npm && rm -rf /var/lib/apt/lists/* \
 && npm ci --no-audit --no-fund && npx playwright install --with-deps chromium

FROM base AS default
