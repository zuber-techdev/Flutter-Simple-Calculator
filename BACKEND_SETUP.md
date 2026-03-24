# Gemini Live WebRTC Proxy Backend Setup

This is the backend WebRTC proxy server that bridges your Flutter Calculator app to Google's Gemini Live API.

## 📋 Prerequisites

- Python 3.8+
- Google Generative AI API Key (get one from [AI Studio](https://aistudio.google.com/apikey))
- pip package manager

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Set Your API Key

```bash
export GEMINI_API_KEY=your_api_key_here
```

On Windows:
```cmd
set GEMINI_API_KEY=your_api_key_here
```

### 3. Run the Server

```bash
python server.py
```

You should see:
```
============================================================
🚀 Gemini Live WebRTC Proxy Server Started!
============================================================
📡 Server listening on: http://0.0.0.0:8765
🔑 API Key configured: ✓
💬 Gemini API ready: ✓

📱 Flutter clients can connect to:
   Local (dev): http://localhost:8765
   Production: https://your-domain.com

🐛 Health check: GET /health
============================================================
```

## 🔌 API Endpoints

### POST `/offer?model=gemini`

Handles WebRTC SDP Offer from Flutter client.

**Request:**
- Content-Type: `application/sdp`
- Body: SDP Offer string

**Response:**
- Content-Type: `application/sdp`
- Body: SDP Answer string
- Status: `200` on success, `500` on error

**Example with curl:**
```bash
curl -X POST \
  -H "Content-Type: application/sdp" \
  --data-binary @offer.sdp \
  http://localhost:8765/offer
```

### GET `/health`

Health check endpoint.

**Response:**
```json
{
  "status": "healthy",
  "active_connections": 0,
  "api_configured": true
}
```

## 🧪 Testing

### Test with Browser (WebRTC Stats)

The server will automatically accept connections from any WebRTC client. Test using:

```bash
# Check server is running
curl http://localhost:8765/health
```

### Test with Flutter App

1. Open the Flutter Calculator app
2. Tap "🎙️ Gemini Live" button
3. Enter proxy URL: `http://localhost:8765`
4. Tap "Connect"

## 📦 Docker Deployment

### Build Docker Image

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY server.py .

ENV GEMINI_API_KEY=""
EXPOSE 8765

CMD ["python", "server.py"]
```

Build:
```bash
docker build -t gemini-live-proxy .
```

Run:
```bash
docker run -e GEMINI_API_KEY=your_key_here -p 8765:8765 gemini-live-proxy
```

## 🌐 Cloud Deployment

### Heroku

```bash
# Create Heroku app
heroku create your-app-name

# Set environment variable
heroku config:set GEMINI_API_KEY=your_key_here

# Deploy
git push heroku main

# View logs
heroku logs --tail
```

Update Flutter app proxy URL to: `https://your-app-name.herokuapp.com`

### AWS AppRunner

1. Push to ECR
2. Create AppRunner service
3. Set environment variables in AppRunner configuration
4. Use service URL as proxy endpoint

### Google Cloud Run

```bash
gcloud run deploy gemini-live \
  --source=. \
  --platform=managed \
  --set-env-vars=GEMINI_API_KEY=your_key_here
```

## 🔒 Production Checklist

- [ ] Use `https://` in production (enable SSL/TLS)
- [ ] Set `GEMINI_API_KEY` as an environment variable (never commit to git)
- [ ] Configure CORS if needed
- [ ] Add rate limiting
- [ ] Implement authentication/authorization
- [ ] Monitor server logs and usage
- [ ] Set up health check monitoring
- [ ] Use a reverse proxy (nginx, CloudFlare)
- [ ] Enable firewall rules for WebRTC (UDP)
- [ ] Test with real Flutter app on mobile

## 📊 Monitoring

### Check Active Connections

```bash
curl http://localhost:8765/health | jq .
```

### View Server Logs

```bash
python server.py 2>&1 | tee server.log
```

### Monitor Resource Usage

```bash
# On Linux/Mac
top
# or
ps aux | grep server.py
```

## 🐛 Troubleshooting

### "GEMINI_API_KEY not set"

Make sure to export the API key before running:
```bash
export GEMINI_API_KEY=your_key_here
python server.py
```

### "Address already in use" error

Another process is using port 8765. Either:
1. Stop the other process
2. Use a different port (modify `web.TCPSite(runner, "0.0.0.0", 8765)`)

### WebRTC connection fails

- Check firewall allows UDP traffic
- Verify `GEMINI_API_KEY` is valid
- Review server logs for errors
- Test health endpoint: `curl http://localhost:8765/health`

### Audio not working

- Verify audio is being captured on client (check Flutter logs)
- Check Gemini API is properly configured
- Review error logs from `server.py`

## 📝 Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    Flutter App                           │
│  (iOS/Android/Web with flutter_webrtc package)          │
└──────────────────────┬──────────────────────────────────┘
                       │
                       │ WebRTC Connection
                       │ Offers/Answers/ICE Candidates
                       │
┌──────────────────────▼──────────────────────────────────┐
│           This WebRTC Proxy Server (Your Backend)       │
│  - Accepts WebRTC connections from clients              │
│  - Manages peer connections                             │
│  - Routes audio to/from Gemini                          │
└──────────────────────┬──────────────────────────────────┘
                       │
                       │ REST API / gRPC
                       │ Audio Streaming
                       │
┌──────────────────────▼──────────────────────────────────┐
│          Google Gemini Live API                         │
│  - Real-time audio processing                           │
│  - AI-powered responses                                 │
│  - Audio synthesis                                      │
└──────────────────────────────────────────────────────────┘
```

## 📚 Resources

- [aiortc Documentation](https://aiortc.readthedocs.io/)
- [aiohttp Documentation](https://docs.aiohttp.org/)
- [Google Generative AI Python SDK](https://ai.google.dev/tutorials/python_quickstart)
- [WebRTC Spec](https://www.w3.org/TR/webrtc/)

## 🤝 Support

For issues with:
- **Flutter app**: See [GEMINI_LIVE_GUIDE.md](flutter_calculator/GEMINI_LIVE_GUIDE.md)
- **Backend server**: Check logs and health endpoint
- **API key**: Visit [Google AI Studio](https://aistudio.google.com/)

---

**Ready to connect? Start the server and open your Flutter app! 🚀**
