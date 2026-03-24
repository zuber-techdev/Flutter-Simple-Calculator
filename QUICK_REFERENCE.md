# ⚡ Gemini Live Quick Reference

## 🚀 Start Using It (3 Commands)

```bash
# 1. Get API key
# Visit: https://aistudio.google.com/apikey

# 2. Start backend
export GEMINI_API_KEY=your_key_here
python server.py

# 3. Open web app
# http://localhost:8080 (already running)
# Click "🎙️ Gemini Live" button → Connect → Talk!
```

---

## 📍 URLs & Ports

| Service | URL | Purpose |
|---------|-----|---------|
| Web App | http://localhost:8080 | Flutter app (running now!) |
| Backend | http://localhost:8765 | WebRTC proxy server |
| Backend Health | http://localhost:8765/health | Check if backend is alive |
| Gemini API | https://aistudio.google.com/apikey | Get your API key |

---

## 🔧 Command Cheat Sheet

```bash
# START BACKEND
python server.py

# WITH API KEY (preferred)
export GEMINI_API_KEY=your_key && python server.py

# CHECK BACKEND HEALTH
curl http://localhost:8765/health

# BUILD FLUTTER (web)
export PATH="/opt/flutter/bin:$PATH"
cd flutter_calculator
flutter build web --release

# RUN FLUTTER (web)
flutter run -d web --web-port=8080

# CLEAN FLUTTER
flutter clean && flutter pub get

# BUILD IOS
flutter build ios

# BUILD ANDROID
flutter build apk
```

---

## 📂 Key Files

| File | What to Do |
|------|-----------|
| `server.py` | Backend WebRTC proxy - **Run this** |
| `flutter_calculator/lib/screen/gemini_live_screen.dart` | UI code - **Customize here** |
| `flutter_calculator/lib/services/gemini_live_service.dart` | WebRTC logic - **Understand this** |
| `BACKEND_SETUP.md` | Deploy guide - **Read before production** |
| `flutter_calculator/GEMINI_LIVE_GUIDE.md` | Flutter dev guide - **Reference this** |

---

## 🧪 Testing Checklist

- [ ] Backend running: `curl http://localhost:8765/health`
- [ ] API key valid: Backend shows ✓ API configured
- [ ] Web app open: http://localhost:8080
- [ ] Gemini Live button visible: Top-right corner
- [ ] Can click Connect: No errors in console
- [ ] Microphone permission: Browser asks (grant it!)
- [ ] Audio works: Speak and listen for response

---

## ❌ If Something's Broken

| Problem | Solution |
|---------|----------|
| "Cannot connect" | Check `curl http://localhost:8765/health` |
| "API key not set" | `export GEMINI_API_KEY=your_key` |
| "Port already in use" | Kill process: `lsof -i :8765` → kill PID |
| "No microphone sound" | Check Settings → Privacy → Microphone |
| "Build error" | `flutter clean && flutter pub get` |
| "AudioContext not allowed" | Refresh page in browser |

---

## 📱 Platform Permissions

**Already configured!** ✅

- iOS: `NSMicrophoneUsageDescription` in Info.plist ✓
- Android: `RECORD_AUDIO` permission in AndroidManifest.xml ✓

No additional setup needed!

---

## 🔌 Architecture at a Glance

```
App (WebRTC)
    ↓
server.py (WebRTC Proxy)
    ↓
Gemini API (Creates responses)
    ↓
server.py (Audio back)
    ↓
App (Plays audio)
```

---

## 🚀 Deployment Quick Links

- **Heroku**: `heroku create app-name && git push heroku main`
- **AWS**: Create App Runner service, set env vars
- **Docker**: `docker build -t proxy . && docker run -e GEMINI_API_KEY=key -p 8765:8765 proxy`
- **Railway**: Connect GitHub repo, set env var
- **Render**: Similar to Railway, free tier available

See `BACKEND_SETUP.md` for detailed steps.

---

## 🎯 Common Tasks

### Test Backend Only
```bash
export GEMINI_API_KEY=key && python server.py
# In another terminal:
curl http://localhost:8765/health
```

### Update Android App
```bash
export PATH="/opt/flutter/bin:$PATH"
cd flutter_calculator
flutter build apk
# APK in flutter_calculator/build/app/outputs/flutter-apk/
```

### Update iOS App
```bash
export PATH="/opt/flutter/bin:$PATH"
cd flutter_calculator
flutter build ios
# Open in Xcode: open ios/Runner.xcworkspace
```

### Debug WebRTC
```bash
# Chrome DevTools → Options → More tools → WebRTC internals
# Shows connection stats, audio levels, etc.
```

---

## 🎤 User Flow

1. User sees "🎙️ Gemini Live" button
2. User taps button → New screen opens
3. Proxy URL auto-filled: `http://localhost:8765`
4. User taps "Connect" button
5. Browser requests microphone permission
6. WebRTC connection established
7. User speaks → Audio sent to backend
8. Backend sends to Gemini
9. Gemini responds → Audio back to app
10. User hears Gemini's response!
11. User taps "Disconnect" when done

---

## 📞 Support Files

- Problems? → `README_GEMINI_LIVE.md` (Overview)
- Deploy issues? → `BACKEND_SETUP.md`
- Flutter code? → `flutter_calculator/GEMINI_LIVE_GUIDE.md`
- Architecture? → `GEMINI_LIVE_SETUP_COMPLETE.md`

---

## 🎓 Code Classes

```dart
// Main service class
GeminiLiveService
  - connectToProxy(url) // Connect to backend
  - disconnect()        // Close connection
  - isConnected (get)   // Check status

// State management
GeminiLiveController    // GetX controller
  - connectToProxy()
  - disconnect()
  - isConnected (Rx)
  - statusMessage (Rx)

// UI
GeminiLiveScreen        // Beautiful Material UI
```

---

## ⚙️ Environment Variables

```bash
# Backend
GEMINI_API_KEY=your_api_key_here  # Required

# Optional
PROXY_PORT=8765                    # Default port
```

---

## 🎉 Done!

Everything is ready. Just:

```bash
export GEMINI_API_KEY=your_key && python server.py
```

Then open http://localhost:8080 and click "🎙️ Gemini Live"!

---

*Last updated: Mar 24, 2026*
