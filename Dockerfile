FROM node:24-bookworm-slim AS node-runtime

FROM python:3.12-slim-bookworm
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUTF8=1 \
    PUPPETEER_SKIP_DOWNLOAD=true \
    PUPPETEER_EXECUTABLE_PATH=/usr/bin/chromium \
    ACHADINHOS_CHROMIUM=/usr/bin/chromium \
    ACHADINHOS_BIND=0.0.0.0 \
    ACHADINHOS_ESTADO=/var/lib/achadinhos \
    ACHADINHOS_CONFIG=/config \
    ACHADINHOS_OCULTAR_CHAVES=1

RUN apt-get update \
    && apt-get install -y --no-install-recommends chromium fonts-liberation fonts-noto-color-emoji ca-certificates libatomic1 tzdata \
    && rm -rf /var/lib/apt/lists/*
COPY --from=node-runtime /usr/local/bin/node /usr/local/bin/node
COPY --from=node-runtime /usr/local/lib/node_modules/npm /usr/local/lib/node_modules/npm
RUN ln -s ../lib/node_modules/npm/bin/npm-cli.js /usr/local/bin/npm \
    && groupadd --gid 10001 achadinhos \
    && useradd --uid 10001 --gid 10001 --create-home achadinhos \
    && install -d -o achadinhos -g achadinhos /var/lib/achadinhos

WORKDIR /app
COPY requirements.txt package.json package-lock.json ./
RUN pip install --no-cache-dir -r requirements.txt \
    && npm ci --omit=dev --no-audit --no-fund \
    && npm cache clean --force

COPY *.py *.cjs ./
COPY painel/ painel/
COPY artes-jr/ artes-jr/
COPY extensao-chrome/ extensao-chrome/
COPY --chmod=755 docker/iniciar.sh /usr/local/bin/iniciar-achadinhos

USER achadinhos
EXPOSE 8768 8772 8000
ENTRYPOINT ["/usr/local/bin/iniciar-achadinhos"]
