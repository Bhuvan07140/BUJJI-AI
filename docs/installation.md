# BUJJI 2.0 — Installation Guide

## System Requirements

- Windows 10/11
- Compatible Python environment
- 8 GB RAM or higher recommended
- NVIDIA GPU optional
- Ollama
- Microphone and speakers
- Webcam for optional vision features

## Installation

Clone the repository:

```bash
git clone https://github.com/Bhuvan07140/BUJJI-AI.git
cd BUJJI-AI
```

Create a Python virtual environment:

```powershell
python -m venv .venv
```

Install dependencies:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Install Ollama from https://ollama.com and download the language model:

```powershell
ollama pull llama3.2:3b
```

Configure the required speech and vision models separately.

Optional online integrations require individual credentials configured through environment variables.

## Launch BUJJI

```powershell
.\.venv\Scripts\python.exe bujji_premium.py
```

## Privacy

Personal databases, authentication credentials, recordings and browser sessions are intentionally excluded.

## Development Status

BUJJI 2.0 is a functional beta. These installation steps are preliminary and have not yet been verified on a clean Windows machine.

Developer: Bhuvan Ram
