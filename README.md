# JARVIS-Inspired AI Assistant

A futuristic desktop and web AI assistant for Windows, built with React, Vite, Tailwind CSS, Framer Motion, Three.js, FastAPI, Electron, SQLite, OpenAI, Whisper-compatible speech recognition, text-to-speech, and safe desktop automation.

## Features

- Cinematic startup boot sequence
- Animated holographic AI orb with rotating scanner rings
- Voice waveform visualization with Web Audio API
- Wake-word-ready backend architecture for "Jarvis"
- OpenAI-powered chat endpoint
- Text-to-speech endpoint using `pyttsx3`
- Safe desktop command automation with confirmations for dangerous actions
- System monitoring: CPU, RAM, disk, battery, network
- Weather endpoint using OpenWeather
- SQLite memory for conversations, commands, and preferences
- Electron shell for a Windows desktop app

## Project Structure

```text
frontend/
  src/
    animations/
    components/
    hooks/
    pages/
    styles/
backend/
  api/
  automation/
  database/
  services/
  voice/
  main.py
electron/
assets/
sounds/
models/
```

## Prerequisites

- Node.js 20+
- Python 3.11+
- Windows 10/11
- Optional: OpenAI API key, OpenWeather API key, Porcupine access key, ElevenLabs API key

## Environment Setup

1. Copy `.env.example` to `.env`.
2. Add your keys.
3. Keep `.env` private.

```powershell
Copy-Item .env.example .env
```

## Backend Install

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

## Frontend Install

```powershell
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`.

## Desktop App

Run the backend first, then:

```powershell
npm install
npm run electron:dev
```

## Build Windows Executable

```powershell
cd frontend
npm run build
cd ..
npm run electron:build
```

The packaged app is created under `dist-electron/`.

## Security Notes

- `/execute-command` only runs commands from an allowlist.
- Shutdown, restart, and similarly dangerous actions require `confirm: true`.
- API keys are read from environment variables and never sent to the frontend.
- Browser and desktop automation should be reviewed before enabling on a shared machine.

## Deployment Guide

For local production:

1. Build frontend with `npm run build` inside `frontend`.
2. Run FastAPI with a production ASGI server such as Uvicorn behind a local service wrapper.
3. Package Electron with `npm run electron:build`.
4. Configure Windows startup only after validating wake word behavior and automation permissions.

For cloud deployment of the API, disable desktop automation endpoints and restrict CORS to trusted origins.

