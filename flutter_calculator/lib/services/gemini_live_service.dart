import 'package:flutter_webrtc/flutter_webrtc.dart';
import 'package:http/http.dart' as http;

/// Service to handle WebRTC connection to Gemini Live Proxy
class GeminiLiveService {
  RTCPeerConnection? _peerConnection;
  MediaStream? _localStream;
  bool _isConnected = false;

  bool get isConnected => _isConnected;

  /// Connects to your Python proxy server via WebRTC
  /// [proxyUrl] Example: "https://your-server-domain.com"
  /// [onAudioReceived] Callback when audio is received from Gemini
  Future<void> connectToProxy(
    String proxyUrl, {
    Function? onAudioReceived,
    Function(String)? onError,
  }) async {
    try {
      _isConnected = false;

      // 1. Get Microphone permissions & stream
      final Map<String, dynamic> mediaConstraints = {
        'audio': true,
        'video': false,
      };
      _localStream =
          await navigator.mediaDevices.getUserMedia(mediaConstraints);

      // 2. Create WebRTC Peer Connection
      final Map<String, dynamic> configuration = {
        "iceServers": [
          // If you ever host this not on the same network, add STUN/TURN servers here
          {"urls": "stun:stun.l.google.com:19302"},
          {"urls": "stun:stun1.l.google.com:19302"},
        ]
      };
      _peerConnection = await createPeerConnection(configuration);

      // 3. Add local microphone track to the connection
      _localStream?.getAudioTracks().forEach((track) {
        _peerConnection?.addTrack(track, _localStream!);
      });

      // 4. Handle incoming audio track from Gemini
      _peerConnection?.onTrack = (RTCTrackEvent event) {
        if (event.track.kind == 'audio') {
          // The flutter_webrtc package automatically routes incoming remote audio
          // to the device speakers! No extra audio player plugin required.
          print("🔊 Receiving Assistant Audio!");
          onAudioReceived?.call();
        }
      };

      // 5. Create SDP Offer
      RTCSessionDescription offer = await _peerConnection!.createOffer();
      await _peerConnection!.setLocalDescription(offer);

      print("📡 Negotiating WebRTC with Proxy...");

      // 6. Send the offer to your Python Proxy Backend
      try {
        final response = await http.post(
          Uri.parse('$proxyUrl/offer?model=gemini'),
          headers: {'Content-Type': 'application/sdp'},
          body: offer.sdp,
        ).timeout(Duration(seconds: 15));

        if (response.statusCode == 200) {
          // 7. Receive and set the SDP Answer
          String answerSdp = response.body;
          RTCSessionDescription answer =
              RTCSessionDescription(answerSdp, 'answer');
          await _peerConnection!.setRemoteDescription(answer);

          _isConnected = true;
          print("✅ Successfully connected to Gemini Live via Proxy!");
        } else {
          final errorMsg =
              "Failed to connect to proxy: ${response.statusCode} - ${response.body}";
          print("❌ $errorMsg");
          onError?.call(errorMsg);
          disconnect();
        }
      } on Exception catch (e) {
        final errorMsg = "Network error connecting to proxy: $e";
        print("❌ $errorMsg");
        onError?.call(errorMsg);
        disconnect();
      }
    } catch (e) {
      final errorMsg = "WebRTC Connection Error: $e";
      print("❌ $errorMsg");
      onError?.call(errorMsg);
      disconnect();
    }
  }

  /// Closes the session and releases the microphone
  void disconnect() {
    _localStream?.getTracks().forEach((track) => track.stop());
    _localStream?.dispose();
    _peerConnection?.close();
    _localStream = null;
    _peerConnection = null;
    _isConnected = false;
    print("🔌 Session disconnected.");
  }

  /// Checks if connected
  bool get connected => _isConnected;
}
