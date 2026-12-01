# Deploy Lumina

Vercel builds the API proxy from the `vercel` directory. The inference service runs Flask, FFmpeg, Whisper, and FLAN-T5 in a separate container.

## Inference service

Build this image from the repository root on a Linux container host. The build downloads the two base models from Hugging Face and extracts the fine-tuned adapter from the checked-in ZIP, which contains the weights required for inference.

```sh
docker build -t lumina-inference .
docker run --rm -p 5000:5000 lumina-inference
curl http://localhost:5000/health
curl -F "text=hello" http://localhost:5000/api/process
```

Expose the inference service at an HTTPS URL reachable by Vercel. The container defaults to port 5000 and honors `PORT`. It uses CPU PyTorch and the existing default `FAST_MODE=1`. Enabling grammar correction requires mounting the actual GEC model files at `/app/models/FINAL_GEC_MODEL_APRIL/FINAL_GEC_MODEL_APRIL`. The container uses the app's FLAN-T5 fallback and the Flutter client's speech playback when Ollama and Coqui are unavailable.

## Vercel

1. Commit the changes to the GitHub repository connected to Vercel.
2. In the Vercel project settings, set **Root Directory** to `vercel`. Leave **Include source files outside of the Root Directory** off.
3. Set `LUMINA_BACKEND_URL` to the inference service's HTTPS base URL and deploy.
4. Verify `GET /health` and post a text message and a small audio sample to `/api/process`. The proxy forwards the original form, JSON, or multipart body. Vercel Functions apply a 4.5 MB request and response body limit.

Build Flutter with `--dart-define=LUMINA_API_URL=https://your-project.vercel.app` to use this deployment.
