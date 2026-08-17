FROM python:3.12-slim

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends gcc libpq-dev curl unzip && rm -rf /var/lib/apt/lists/*

# Xray-core واقعی رو دانلود می‌کنیم؛ همین باینری توسط xray_manager.py اجرا میشه
RUN mkdir -p /app/bin && \
    curl -sfL -o /tmp/xray.zip https://github.com/XTLS/Xray-core/releases/download/v26.7.28/Xray-linux-64.zip && \
    unzip -oq /tmp/xray.zip -d /app/bin && \
    rm -f /tmp/xray.zip /app/bin/geoip.dat /app/bin/geosite.dat && \
    chmod +x /app/bin/xray

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Railway پورت رو با متغیر PORT مشخص می‌کنه
CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
