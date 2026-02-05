# QUERIOSITY · Technical Deep Dive

## 🧱 Project Architecture

Queriosity is built as a three-tier AI application:

### 1. HVAC Knowledge Training Engine (Backend)
- **RAG Integration**: Uses `LangChain` and `ChromaDB` to index HVAC documentation (`.txt` files) located in `hvac_docs/`.
- **Socratic Reasoning**: Powered by `GPT-4o`, the engine doesn't provide answers but asks guiding questions to lead the learner to the correct conclusion.
- **Safety Boundaries**: Implements strict checks for EPA 608 and OSHA standards.

### 2. Voice Interaction System
- **Input (STT)**: Uses `SpeechRecognition` with the Google Speech API to capture user responses in real-time.
- **Output (TTS)**: Implements browser-native Web Speech API for zero-latency, click-free audio playback. This ensures the "Mentor" voice feels present and integrated.

### 3. Streamlit Training Interface (Frontend)
- **Glassmorphic UI**: Uses custom CSS and SVG overlays to create a "Training Lab" atmosphere.
- **Cognitive Identity System**: A custom logic engine that tracks "Reflections". As reflections increase, the system evolves the user's `Identity` (e.g., HVAC Technician -> HVAC Expert-in-Training).
- **Growth Tracking**: Uses real-time data visualization (Streamlit line charts) to show longitudinal progress.

## 🧬 Identity Evolution & Milestones

The core innovation of Queriosity is the **Identity Evolution System**:
- **5 Reflections**: Milestone reached. Foundation awareness.
- **15 Reflections**: Identity upgrade to "HVAC Technician".
- **30 Reflections**: Identity upgrade to "HVAC Expert-in-Training".

Milestones trigger unique auditory feedback and "Milestone Stories" that narrate the learner's journey.

## 🐳 Docker Setup & Deployment

The system is configured for containerized deployment:

### Dockerfile Components
- **Base**: `python:3.10-slim`
- **Dependencies**: Includes `portaudio19-dev` for audio processing and `build-essential` for compiling Python wheels.
- **Port**: Exposes `8501` for Streamlit access.

### Deployment Steps
1. Ensure your `.env` file is ready.
2. Build the image: `docker build -t queriosity .`
3. Run the image: `docker run -p 8501:8501 --env-file .env queriosity`
4. Access the lab at `http://localhost:8501`.

---
*Queriosity: Training the next generation of Master Technicians.*
