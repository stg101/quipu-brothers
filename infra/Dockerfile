FROM node:22-bookworm-slim AS frontend
WORKDIR /build
COPY app/package.json app/package-lock.json ./
RUN npm ci
COPY app/index.html app/reto.html app/recorrido.html app/metodologia.html app/yupana.html app/tsconfig.web.json app/vite.config.mts app/historical-slides.mts ./
COPY app/src ./src
COPY historia /historia
RUN npm run build
RUN mkdir -p dist/assets/licenses && \
    cp node_modules/@fontsource-variable/dm-sans/LICENSE dist/assets/licenses/dm-sans-OFL.txt && \
    cp node_modules/@fontsource/ibm-plex-mono/LICENSE dist/assets/licenses/ibm-plex-mono-OFL.txt

FROM python:3.12-slim-bookworm
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PORT=8080
WORKDIR /app
RUN useradd --create-home --uid 10001 demo
COPY --from=frontend /build/dist ./app/dist
COPY app/demo/server.py ./app/demo/server.py
COPY infra/server.py infra/auth-bootstrap.js ./infra/
COPY README.md BASES.md AGENTS.md LICENSE ./
COPY recursos/equipo/hallazgos ./recursos/equipo/hallazgos
COPY recursos/equipo/notas ./recursos/equipo/notas
COPY ["recursos/oficiales/Algoritmo.Bootcamp/Algoritmo Detalle.md", "./recursos/oficiales/Algoritmo.Bootcamp/Algoritmo Detalle.md"]
USER 10001
EXPOSE 8080
CMD ["python3", "infra/server.py"]
