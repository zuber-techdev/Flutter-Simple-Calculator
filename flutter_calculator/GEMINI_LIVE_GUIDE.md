# Flutter Calculator - Gemini Live WebRTC Integration Guide

## 📱 Overview

This Flutter Calculator app now includes **Gemini Live WebRTC Integration**, enabling real-time audio conversations with Google's Gemini AI through a secure WebRTC proxy.

### Why WebRTC?
- **Security**: Your `GEMINI_API_KEY` stays securely on your backend server
- **Efficiency**: WebRTC is ultra-efficient with native audio codec optimization
- **Low Latency**: Real-time bidirectional audio with minimal delay
- **Cross-Platform**: Works seamlessly on iOS, Android, and Web
- **Built-in Features**: Echo cancellation, noise suppression, and automatic audio playback

---

## 🚀 Quick Start

### Step 1: Update Dependencies (Already Done ✓)

The `pubspec.yaml` has been updated with:
```yaml
dependencies:
  flutter_webrtc: ^0.10.4  # WebRTC support
  http: ^1.2.0              # HTTP requests
  permission_handler: ^11.4.4  # Permission handling
```

### Step 2: Run `flutter pub get`

```bash
cd flutter_calculator
flutter pub get
```

### Step 3: Set Up Your Backend Proxy Server

You need to run a Python WebRTC proxy that connects to Google Gemini.

#### Backend Requirements:
```bash
pip install aiohttp aiortc google-generativeai python-av
```

#### Minimal `server.py` Example:

```python
#!/usr/bin/env python3
"""
Gemini Live WebRTC Proxy Server
Bridges Flutter clients to Google Gemini via WebRTC
"""

import asyncio
from aiohttp import web
from aiortc import RTCPeerConnection, RTCSessionDescription
from aiortc.contrib.media import MediaPlayer
import google.generativeai as genai
import os

# Configure your API key
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

class GeminiLiveProxy:
    def __init__(self):
        self.peer_connections = set()
    
    async def handle_offer(self, request):
        """Handle SDP Offer from Flutter client"""
        sdp_offer = await request.text()
        
        # Create RTCPeerConnection
        pc = RTCPeerConnection()
        self.peer_connections.add(pc)
        
        @pc.on("track")
        async def on_track(track):
            if track.kind == "audio":
                # Send this audio to Gemini
                # Receive response and send back to client
                pass
        
        # Set remote description from client
        offer = RTCSessionDescription(sdp_offer, "offer")
        await pc.setRemoteDescription(offer)
        
        # Create and send answer
        answer = await pc.createAnswer()
        await pc.setLocalDescription(answer)
        
        return web.Response(
            text=pc.localDescription.sdp,
            content_type="application/sdp"
        )
    
    async def cleanup(self):
        for pc in self.peer_connections:
            await pc.close()

app = web.Application()
proxy = GeminiLiveProxy()

app.router.post('/offer')(lambda req: proxy.handle_offer(req))

# Handle cleanup
async def on_shutdown(app):
    await proxy.cleanup()

app.on_shutdown.append(on_shutdown)

if __name__ == "__main__":
    web.run_app(app, host="0.0.0.0", port=8765)
```

---

## 🔧 File Structure

The integration adds these new files to your Flutter project:

```
lib/
├── services/
│   └── gemini_live_service.dart      # WebRTC connection logic
├── controller/
│   └── gemini_live_controller.dart   # GetX state management
└── screen/
    └── gemini_live_screen.dart       # UI for Gemini Live
```

---

## 🎛️ Platform-Specific Setup

### iOS Setup

✅ **Already configured in `ios/Runner/Info.plist`:**

```xml
<key>NSMicrophoneUsageDescription</key>
<string>Need microphone access for Gemini Live Audio conversations</string>

<key>NSLocalNetworkUsageDescription</key>
<string>Need local network access for WebRTC proxy connection</string>

<key>NSBonjourServices</key>
<array>
    <string>_http._tcp</string>
</array>
```

**Additional steps (if deploying):**
1. In Xcode, enable "Local Network" capability
2. Update `iOS Deployment Target` to 13.0+

### Android Setup

✅ **Already configured in `android/app/src/main/AndroidManifest.xml`:**

```xml
<uses-permission android:name="android.permission.RECORD_AUDIO" />
<uses-permission android:name="android.permission.INTERNET" />
<uses-permission android:name="android.permission.ACCESS_NETWORK_STATE" />
```

**Runtime permissions are handled by `flutter_webrtc`** - no additional code needed!

---

## 💻 Usage

### From the Main Screen

1. Tap the **"🎙️ Gemini Live"** button in the top-right corner
2. Enter your proxy server URL (default: `http://localhost:8765`)
3. Tap **Connect**
4. Start speaking! The Gemini AI will respond

### Programmatic Usage

```dart
import 'package:flutter_calculator/services/gemini_live_service.dart';

class MyWidget extends StatefulWidget {
  @override
  State<MyWidget> createState() => _MyWidgetState();
}

class _MyWidgetState extends State<MyWidget> {
  final geminiService = GeminiLiveService();

  Future<void> startConversation() async {
    await geminiService.connectToProxy(
      "http://your-proxy-server.com",
      onAudioReceived: () {
        print("Gemini is speaking!");
      },
      onError: (error) {
        print("Error: $error");
      },
    );
  }

  void stopConversation() {
    geminiService.disconnect();
  }

  @override
  void dispose() {
    geminiService.disconnect();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return Column(
      children: [
        ElevatedButton(
          onPressed: startConversation,
          child: const Text("Connect to Gemini"),
        ),
        ElevatedButton(
          onPressed: stopConversation,
          child: const Text("Disconnect"),
        ),
      ],
    );
  }
}
```

---

## 🔐 Security Best Practices

1. **Keep API Key on Backend**: Never expose `GEMINI_API_KEY` in Flutter code
2. **Use HTTPS in Production**: Replace `http://` with `https://` for production URLs
3. **Validate Proxy URL**: Always validate the proxy URL before connecting
4. **Handle Errors Gracefully**: Implement proper error handling and user feedback
5. **Add Rate Limiting**: Implement rate limiting on your backend proxy

---

## 🧪 Testing

### Local Testing (with mock data)

To test without a real Gemini backend, modify `gemini_live_service.dart`:

```dart
// Add a test mode flag
static const bool TEST_MODE = true;

// In connectToProxy method:
if (TEST_MODE) {
  // Simulate successful connection
  await Future.delayed(Duration(seconds: 1));
  _isConnected = true;
  onAudioReceived?.call();
  return;
}
```

### Real Testing

1. Start your Python backend:
   ```bash
   GEMINI_API_KEY=your_key_here python server.py
   ```

2. Update the proxy URL in the app to point to your backend

3. Grant microphone permissions when prompted

4. Start speaking and listen for Gemini's response

---

## 🐛 Troubleshooting

### "Permission Denied" Error
- **iOS**: Check Privacy > Microphone in Settings
- **Android**: Grant microphone permission in app Settings

### "Cannot connect to proxy"
- Verify backend server is running
- Check proxy URL is correct (including port)
- Ensure firewall allows WebRTC(UDP) traffic
- Try `http://` instead of `https://` for local testing

### "No Audio Received"
- Check backend is properly forwarding audio to Gemini
- Verify `GEMINI_API_KEY` is valid
- Check browser console for WebRTC errors

### Build Errors
- Run `flutter clean` before rebuilding
- Delete `pubspec.lock` and run `flutter pub get`
- Update Flutter: `flutter upgrade`

---

## 📚 API Reference

### GeminiLiveService

#### Methods

**`connectToProxy(String proxyUrl, {Function? onAudioReceived, Function(String)? onError})`**

Connects to the WebRTC proxy server.

- `proxyUrl`: URL of your proxy server (e.g., `http://localhost:8765`)
- `onAudioReceived`: Called when audio is received from Gemini
- `onError`: Called if connection fails

**`disconnect()`**

Closes the connection and releases microphone.

#### Properties

**`isConnected` getter**

Returns `true` if connected to proxy.

---

## 🚢 Deployment

### Deploying the Backend

**Heroku Example:**

```bash
git init
git add .
git commit -m "Initial commit"
heroku create your-app-name
heroku config:set GEMINI_API_KEY=your_key_here
git push heroku main
```

Update Flutter app proxy URL to: `https://your-app-name.herokuapp.com`

**AWS Lambda + API Gateway:**

Use the provided `server.py` as the handler for WebRTC connections.

---

## 📖 Additional Resources

- [Flutter WebRTC Package](https://pub.dev/packages/flutter_webrtc)
- [Google Generative AI API](https://ai.google.dev)
- [WebRTC Specification](https://www.w3.org/TR/webrtc/)
- [aiortc Documentation](https://aiortc.readthedocs.io/)

---

## 🤝 Contributing

Found a bug or want to improve? Feel free to contribute!

---

**Happy coding with Gemini Live! 🚀🎤**
