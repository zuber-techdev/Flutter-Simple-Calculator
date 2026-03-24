#!/usr/bin/env python3
"""
Gemini Live WebRTC Proxy Server
Bridges Flutter clients to Google Gemini via WebRTC

Usage:
    export GEMINI_API_KEY=your_api_key_here
    python server.py

Requirements:
    pip install aiohttp aiortc google-generativeai python-av
"""

import asyncio
import json
import logging
import os
import sys
from typing import Set

from aiohttp import web
from aiortc import RTCPeerConnection, RTCSessionDescription, RTCIceConnectionState
import google.generativeai as genai

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Configure Gemini API
API_KEY = os.getenv("GEMINI_API_KEY")
if not API_KEY:
    logger.error("❌ GEMINI_API_KEY environment variable not set!")
    logger.error("Set it with: export GEMINI_API_KEY=your_key_here")
    sys.exit(1)

genai.configure(api_key=API_KEY)


class GeminiLiveProxy:
    """WebRTC Proxy that connects Flutter clients to Gemini Live"""

    def __init__(self):
        self.peer_connections: Set[RTCPeerConnection] = set()
        self.sessions = {}

    async def handle_offer(self, request: web.Request) -> web.Response:
        """
        Handle WebRTC Offer from Flutter client
        POST /offer?model=gemini
        """
        try:
            # Get the SDP offer from client
            sdp_offer = await request.text()
            model = request.query.get("model", "gemini")

            logger.info(f"📨 Received SDP Offer from Flutter client")

            # Create RTCPeerConnection
            pc = RTCPeerConnection()
            self.peer_connections.add(pc)

            # Generate a session ID
            session_id = f"session_{len(self.sessions)}"
            self.sessions[session_id] = {
                "pc": pc,
                "model": model,
                "audio_samples": [],
            }

            @pc.on("connectionstatechange")
            async def on_connectionstatechange():
                logger.info(f"❄️ ICE connection state: {pc.iceConnectionState}")
                if pc.iceConnectionState == RTCIceConnectionState.FAILED:
                    await pc.close()
                    self.peer_connections.discard(pc)

            @pc.on("track")
            async def on_track(track):
                """Receive audio from Flutter client"""
                logger.info(
                    f"🎤 Received {track.kind} track from client (session: {session_id})"
                )

                if track.kind == "audio":
                    # TODO: Process audio frames and send to Gemini
                    # Example:
                    # while True:
                    #     frame = await track.recv()
                    #     # Convert frame to PCM audio
                    #     # Send to Gemini Live API
                    #     # Receive response
                    #     # Send back to client
                    pass

            # Set remote description (the offer from client)
            offer = RTCSessionDescription(sdp_offer, "offer")
            await pc.setRemoteDescription(offer)
            logger.info("✓ Set remote description from offer")

            # Create answer
            answer = await pc.createAnswer()
            await pc.setLocalDescription(answer)
            logger.info("✓ Created and set local description (answer)")

            # Return the answer as SDP
            logger.info(
                f"📤 Sending SDP Answer back to Flutter client (session: {session_id})"
            )
            return web.Response(
                text=pc.localDescription.sdp,
                content_type="application/sdp",
                status=200,
            )

        except Exception as e:
            logger.error(f"❌ Error handling offer: {e}", exc_info=True)
            return web.Response(
                text=f"Error: {str(e)}",
                status=500,
                content_type="text/plain",
            )

    async def handle_health(self, request: web.Request) -> web.Response:
        """Health check endpoint"""
        return web.Response(
            text=json.dumps(
                {
                    "status": "healthy",
                    "active_connections": len(self.peer_connections),
                    "api_configured": bool(API_KEY),
                }
            ),
            content_type="application/json",
        )

    async def cleanup(self):
        """Close all peer connections"""
        logger.info(f"🧹 Cleaning up {len(self.peer_connections)} peer connections...")
        for pc in self.peer_connections:
            try:
                await pc.close()
            except Exception as e:
                logger.error(f"Error closing peer connection: {e}")
        self.peer_connections.clear()
        self.sessions.clear()


async def create_app():
    """Create and configure the web application"""
    app = web.Application()
    proxy = GeminiLiveProxy()

    # Routes
    app.router.post("/offer")(proxy.handle_offer)
    app.router.get("/health")(proxy.handle_health)

    # Cleanup on shutdown
    async def on_shutdown(app):
        await proxy.cleanup()

    app.on_shutdown.append(on_shutdown)

    return app


async def main():
    """Start the WebRTC proxy server"""
    app = await create_app()

    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, "0.0.0.0", 8765)
    await site.start()

    logger.info("=" * 60)
    logger.info("🚀 Gemini Live WebRTC Proxy Server Started!")
    logger.info("=" * 60)
    logger.info(f"📡 Server listening on: http://0.0.0.0:8765")
    logger.info(f"🔑 API Key configured: {'✓' if API_KEY else '✗'}")
    logger.info(f"💬 Gemini API ready: {'✓' if API_KEY else '✗'}")
    logger.info("")
    logger.info("📱 Flutter clients can connect to:")
    logger.info("   Local (dev): http://localhost:8765")
    logger.info("   Production: https://your-domain.com")
    logger.info("")
    logger.info("🐛 Health check: GET /health")
    logger.info("=" * 60)

    # Keep the server running
    try:
        await asyncio.Event().wait()
    except KeyboardInterrupt:
        logger.info("\n⏹️  Shutting down gracefully...")
        await runner.cleanup()


if __name__ == "__main__":
    # Validate API key
    if not API_KEY:
        print("❌ Error: GEMINI_API_KEY not set")
        print("\nSet your API key before running:")
        print("  export GEMINI_API_KEY=your_api_key_here")
        print("  python server.py")
        sys.exit(1)

    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("\n👋 Server stopped")
