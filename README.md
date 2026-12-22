# Queriosity HVAC Training Lab

Queriosity helps HVAC trainees practice reasoning through questions with a conversational mentor. The Streamlit interface supports typed reflections, optional microphone input and browser speech playback. The mentor uses the HVAC documents in `hvac_docs/` as context.

## Local setup

You need Python 3.10 or newer, an OpenAI API key and a working audio input device if you want to speak. PyAudio may also require PortAudio development libraries on your operating system.

1. Create and activate a virtual environment.

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

   On macOS or Linux, activate it with `source .venv/bin/activate`.

2. Install the dependencies.

   ```sh
   python -m pip install -r requirements.txt
   ```

3. Copy `.env.example` to `.env` and set `OPENAI_API_KEY` to your API key.

4. Start the lab.

   ```sh
   streamlit run app.py
   ```

   Open the address printed by Streamlit, usually http://localhost:8501.

The first mentor response can take longer because the embedding model and document index need to initialize. The model may be downloaded on first use. Progress is saved to `user_history.json` in the project directory and restored when you enter the same name.

## Voice input

The speech recognizer uses the microphone attached to the **Streamlit server**. It does not capture a remote visitor's browser microphone. Recognized audio is sent to Google's speech recognition service. Text reflections and retrieved document context are sent to OpenAI when generating mentor responses.

Use **LIVE ON** to start periodic listening and **LIVE OFF** to stop. Each listening attempt can briefly delay interaction while the server waits for audio or recognition. Typed input works without a microphone. Browser speech playback depends on the browser's speech synthesis support.

## Docker

```sh
docker build -t queriosity-hvac .
docker run --rm -p 8501:8501 --env-file .env queriosity-hvac
```

Open http://localhost:8501. The container needs access to an audio device for microphone input. Without one, use typed reflections. Persist `user_history.json` and `data/` when running in a container if you want progress and the index to survive container replacement.

## Project layout

- `app.py` contains the Streamlit interface and training flow.
- `backend/rag_engine.py` loads and searches the document index.
- `backend/voice_engine.py` handles microphone input.
- `hvac_docs/` contains the training reference documents.
- `EXPLANATION.md` describes the application flow and progress tracking.

To add training material, place text or Markdown files in `hvac_docs/`. The index is stored in `data/chromadb`. Restart the app after changing documents to load the updated index.
