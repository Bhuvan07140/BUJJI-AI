<div align="center">

<img src="assets/bujji_logo.png" width="150" alt="BUJJI Logo">

# BUJJI 2.0

### Multimodal Agentic Personal AI Assistant

**Listen. Think. See. Remember. Act.**

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![Ollama](https://img.shields.io/badge/Ollama-Local_AI-black)
![PySide6](https://img.shields.io/badge/PySide6-41CD52)
![Windows](https://img.shields.io/badge/Platform-Windows-0078D4)
![Status](https://img.shields.io/badge/Status-Beta-blueviolet)

Designed and Developed by **Bhuvan Ram**

</div>

---

## Overview

BUJJI is a local-first, multimodal personal AI
assistant designed to integrate conversational AI,
voice interaction, computer vision, persistent memory
and Windows desktop automation into a unified system.

The project explores practical AI systems engineering,
human-computer interaction and agentic task execution
using locally hosted language models.

## Key Features

| Module | Capabilities |
|---|---|
| AI Intelligence | Local LLM inference and contextual conversation |
| Voice | Wake-word activation, speech recognition and emotional TTS |
| Personal Memory | Persistent facts and contextual recall |
| Desktop Automation | Application, file and window management |
| Computer Vision | Screen analysis and visual debugging |
| Camera | Object detection and scene analysis |
| Agentic AI | Multi-step planning and sequential execution |
| Safety | User confirmation and restricted agent operations |
| Recovery | Failure classification and recovery suggestions |
| Productivity | Reminders, alarms and recurring schedules |
| Communication | Configurable Gmail and WhatsApp integrations |
| System Monitoring | Battery, CPU, RAM and GPU information |
| Interface | Premium GUI, floating mode and system tray |

## System Architecture

```mermaid
flowchart TD
    A[Voice Input] --> D[Central Intelligence]
    B[Text Input] --> D
    C[Visual Input] --> D
    D --> E[Intent Recognition]
    D --> F[Context Engine]
    D --> G[Local LLM]
    E --> H[Task Planner]
    H --> I[User Confirmation]
    I --> J[Sequential Executor]
    J --> K[Windows Tools]
    K --> L[Execution Verification]
    L --> M[Failure Recovery]
    L --> N[Response Engine]
    G --> N
    N --> O[Voice Output]
    N --> P[Premium GUI]
```

The diagram represents the high-level system design.
Individual modules have different integration and
testing maturity levels.

## Agentic Task Execution

Example request:

> Open Calculator, open Notepad and check my battery.

BUJJI prepares a structured execution plan, requests
user approval and executes supported operations in
sequence.

The agent stops when an operation fails or cannot
be verified.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application development |
| Llama 3.2 | Local language model |
| Ollama | LLM inference |
| PySide6 | Desktop GUI |
| Vosk | Offline wake-word recognition |
| SpeechRecognition | Speech-to-text |
| Edge TTS | Voice synthesis |
| OpenCV | Computer vision |
| YOLO | Object detection |
| SQLite | Persistent memory |
| PyWin32 | Windows automation |
| Psutil | System monitoring |
| PyInstaller | Executable launcher |
| Inno Setup | Windows installer |

## Project Structure

```text
BUJJI-AI/
├── assets/
├── config/
├── core/
├── intelligence/
├── interface/
├── proactive/
├── security/
├── tests/
├── tools/
├── vision/
├── voice/
├── handsfree_app.py
├── bujji_premium.py
├── bujji_launcher.py
├── requirements.txt
└── README.md
```

## Example Commands

- Hey Bujji
- Explain artificial intelligence
- Open Chrome
- Open the latest PDF
- Check my battery percentage
- Look at my screen
- Set a timer for five minutes
- Open Calculator and open Notepad
- Minimize Bujji
- Shutdown Bujji

## Installation

BUJJI is currently a Windows-focused beta.

The application requires a compatible Python
environment, Ollama and separately configured
speech and vision models.

A reproducible installation guide is being prepared.

Personal credentials, databases, browser sessions
and large model files are intentionally excluded
from this repository.

## Privacy and Security

- Local-first language model inference.
- Local personal memory storage.
- Explicit approval for supported multi-step plans.
- Restricted agent execution.
- No automatic retries after uncertain operations.
- Online services require separate configuration.

## Current Limitations

- Some speech and communication features require internet.
- Agent execution supports a restricted set of operations.
- Camera and vision capabilities require local models.
- The Windows launcher requires an existing backend.
- Comprehensive performance and security benchmarks
  are still pending.
- Installation on a clean machine is not yet verified.

## Development Roadmap

- Improve response latency.
- Strengthen execution verification.
- Improve cross-machine installation.
- Expand automated testing.
- Improve privacy and permission management.

## Author

**Bhuvan Ram**

B.Tech - Computer Science and Engineering
(Artificial Intelligence and Data Science)

Interests: AI Systems, Generative AI, Agentic AI,
Machine Learning and LLMOps.

---

<div align="center">

**BUJJI - Your Personal Intelligence**

Built as an independent AI engineering project.

</div>

## Technical Documentation

- [System Architecture](docs/architecture.md)

