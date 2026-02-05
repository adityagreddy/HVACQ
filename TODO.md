# TODO for LIVE ON/OFF Button Implementation

1. Update backend/voice_engine.py: Change pause_threshold from 2.0 to 4.0.
2. Update app.py: Add 'live_listening' to session state initialization.
3. Update app.py: Replace the "🎤 VOICE INPUT" button with a toggle button labeled "LIVE ON" or "LIVE OFF" based on state.
4. Update app.py: Add logic in lab() function to continuously listen and process input when live_listening is True.
5. Test the implementation to ensure toggle works and listening pauses at 4 seconds.
