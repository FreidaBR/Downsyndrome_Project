FROM python:3.12-slim

WORKDIR /app
ENV HF_HOME=/opt/huggingface \
    PYTHONUNBUFFERED=1

RUN apt-get update && apt-get install -y --no-install-recommends ffmpeg libsndfile1 \
    && rm -rf /var/lib/apt/lists/*
RUN pip install --no-cache-dir --index-url https://download.pytorch.org/whl/cpu "torch>=2.6,<3"
COPY requirements.inference.txt .
RUN pip install --no-cache-dir -r requirements.inference.txt
RUN hf download openai/whisper-medium && hf download google/flan-t5-small

COPY app.py main.py assistant.py 9_pipeline.py ./
COPY whisper-kids-speech-model.zip /tmp/whisper-kids-speech-model.zip
RUN python -m zipfile -e /tmp/whisper-kids-speech-model.zip whisper-kids-speech-model \
    && rm /tmp/whisper-kids-speech-model.zip

EXPOSE 5000
CMD ["sh", "-c", "exec gunicorn --bind 0.0.0.0:${PORT:-5000} --timeout 120 app:app"]
