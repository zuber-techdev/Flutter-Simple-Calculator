import 'package:get/get.dart';
import 'package:flutter_calculator/services/gemini_live_service.dart';

class GeminiLiveController extends GetxController {
  final geminiService = GeminiLiveService();

  var isConnected = false.obs;
  var isLoading = false.obs;
  var statusMessage = "Ready to connect".obs;
  var errorMessage = "".obs;

  Future<void> connectToProxy(String proxyUrl) async {
    if (proxyUrl.isEmpty) {
      errorMessage.value = "Please enter a proxy URL";
      return;
    }

    isLoading.value = true;
    errorMessage.value = "";
    statusMessage.value = "Connecting to Gemini Live...";

    await geminiService.connectToProxy(
      proxyUrl,
      onAudioReceived: () {
        statusMessage.value = "🔊 Receiving audio from Gemini...";
      },
      onError: (error) {
        errorMessage.value = error;
        isConnected.value = false;
        isLoading.value = false;
      },
    );

    isConnected.value = geminiService.connected;
    isLoading.value = false;

    if (isConnected.value) {
      statusMessage.value = "✅ Connected to Gemini Live!";
    }
  }

  void disconnect() {
    geminiService.disconnect();
    isConnected.value = false;
    statusMessage.value = "Disconnected";
    errorMessage.value = "";
  }

  @override
  void onClose() {
    geminiService.disconnect();
    super.onClose();
  }
}
