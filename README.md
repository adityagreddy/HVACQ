# QUERIOSITY · HVAC Socratic Training Lab v2.0

> [!IMPORTANT]
> Queriosity is NOT a chatbot. It is a voice-first Socratic reasoning engine designed to train HVAC technicians by guiding them through critical thinking and troubleshooting.

## 🚀 Quick Start

1. **Clone the repository**
2. **Install dependencies**:
   ```powershell
   pip install -r requirements.txt
   ```
3. **Configure Environment**:
   Create a `.env` file with your OpenAI API key:
   ```env
   OPENAI_API_KEY=sk-your-key-here
   ```
4. **Run the Lab**:
   ```powershell
   streamlit run app.py
   ```

## 🎙️ Core Features

- **Voice-First Design**: Autonomous onboarding and training loop using Web Speech API (TTS) and Google Speech Recognition (STT).
- **RAG Knowledge Base**: Integrated HVAC documentation (Refrigeration, Electrical, Safety) powering the mentor's responses.
- **Cognitive Identity System**: Tracks thinking patterns and evolves your professional identity from "Trainee" to "Expert".
- **Glassmorphic UI**: Premium, high-fidelity laboratory interface designed for focus and clarity.

## 🐳 Docker Deployment

The app is fully dockerized for easy deployment.

1. **Build the image**:
   ```bash
   docker build -t queriosity-hvac .
   ```
2. **Run the container**:
   ```bash
   docker run -p 8501:8501 --env OPENAI_API_KEY=sk-your-key-here queriosity-hvac
   ```

---
*Created with ❤️ for HVAC Professionals.*
