FROM python:3.11-slim

WORKDIR /app

RUN apt update && apt install -y curl git && \
    curl -fsSL https://deb.nodesource.com/setup_20.x | bash - && \
    apt install -y nodejs

COPY backend /app/backend
WORKDIR /app/backend
RUN pip install -r requirements.txt
# 安装 aider（pip安装，非常方便）
RUN pip install aider-chat

ENV AGENT_API_KEY=""
ENV AGENT_BASE_URL=""
ENV AGENT_MODEL_NAME="linext-5.3-luna"

EXPOSE 8000
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
