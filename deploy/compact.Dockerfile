FROM node:22-bookworm-slim AS ui
WORKDIR /ui
COPY frontend/package*.json ./
RUN npm ci --no-audit --no-fund
COPY frontend/ .
ENV NEXT_TELEMETRY_DISABLED=1 NEXT_PUBLIC_API_BASE_URL=/api/v1
ARG NEXT_PUBLIC_SUPABASE_URL
ARG NEXT_PUBLIC_SUPABASE_ANON_KEY
RUN node --input-type=module -e 'import {checkDeployment} from "./scripts/check-deployment.mjs";import fs from "node:fs"; const {NEXT_PUBLIC_SUPABASE_URL:url,NEXT_PUBLIC_SUPABASE_ANON_KEY:key}=process.env; if(url||key){const checks=checkDeployment(process.env).checks;if(!checks.supabase_https_origin||!checks.supabase_public_key_shape)process.exit(1)}fs.writeFileSync("/public-config.json",JSON.stringify([url,key]))' && npm run build

FROM debian:bookworm-slim AS asr
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates curl cmake g++ make
WORKDIR /src
RUN curl -fsSL --retry 3 https://github.com/ggml-org/whisper.cpp/archive/refs/tags/v1.9.6.tar.gz -o src.tgz && tar xzf src.tgz --strip-components=1 && \
    cmake -S . -B build -DCMAKE_BUILD_TYPE=Release -DGGML_NATIVE=OFF -DGGML_OPENMP=OFF -DBUILD_SHARED_LIBS=OFF -DWHISPER_BUILD_TESTS=OFF && \
    cmake --build build --target whisper-cli -j 2
RUN curl -fsSL --retry 3 https://huggingface.co/ggerganov/whisper.cpp/resolve/5359861c739e955e79d9a303bcbc70fb988958b1/ggml-tiny-q5_1.bin -o /tiny.bin && \
    echo "818710568da3ca15689e31a743197b520007872ff9576237bda97bd1b469c3d7  /tiny.bin" | sha256sum -c -

FROM python:3.12-slim-bookworm
RUN apt-get update && apt-get install -y --no-install-recommends ffmpeg ca-certificates libstdc++6 && rm -rf /var/lib/apt/lists/*
WORKDIR /backend
COPY backend/requirements.txt .
RUN grep -vE '^(chromadb|pytest|mypy|ruff|alembic)==' requirements.txt > runtime.txt && pip install --no-cache-dir -r runtime.txt
COPY --from=asr /src/build/bin/whisper-cli /usr/local/bin/
COPY --from=asr /tiny.bin /opt/tiny.bin
COPY --from=ui /usr/local/bin/node /usr/local/bin/
COPY --from=ui /ui/.next/standalone /ui/
COPY --from=ui /ui/.next/static /ui/.next/static
COPY --from=ui /ui/public /ui/public
COPY --from=ui /public-config.json /opt/public-config.json
COPY backend/app app
COPY backend/scripts/video_worker.py scripts/video_worker.py
COPY deploy/supabase-root-2021.crt /opt/supabase-root.crt
COPY deploy/compact.py .
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
RUN useradd -m preview && mkdir -p /ui/.next/cache && chown preview /ui/.next/cache && node --version && whisper-cli --help
USER preview
EXPOSE 10000
CMD ["python", "compact.py"]
