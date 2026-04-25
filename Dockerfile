FROM python:3.14-alpine

LABEL org.opencontainers.image.authors="Marco Walther <marco@sonic.net>"
LABEL org.opencontainers.image.description="An implementation of a Prometheus exporter for Emporia Vue power monitoring devices"
LABEL org.opencontainers.image.source=https://github.com/mw46d/ecoflow_pvoutput
LABEL org.opencontainers.image.licenses=GPL-3.0

COPY . /app
RUN apk add --no-cache bash supercronic && \
    ( \
        cd /app && \
        pip install . && \
        mv startup/startup.sh startup/crontab / \
    ) && \
    rm -rf /app

CMD [ "/startup.sh" ]
