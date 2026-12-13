FROM node:22-alpine AS ui
WORKDIR /build
RUN npm install --ignore-scripts react@18.3.1 react-dom@18.3.1
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && useradd -m lab && mkdir /data && chown lab /data
COPY app.py detector.py engine.py index.html ./
COPY --from=ui /build/node_modules/react/umd/react.production.min.js react.js
COPY --from=ui /build/node_modules/react-dom/umd/react-dom.production.min.js react-dom.js
USER lab
ENV MODE=compose RESILIX_DB=/data/incidents.sqlite
CMD ["python","app.py"]
