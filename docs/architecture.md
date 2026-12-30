# BUJJI 2.0 - System Architecture

## 1. Introduction

BUJJI is a modular, local-first personal AI assistant
developed for Windows.

The project explores multimodal AI integration,
agentic task execution, human-computer interaction,
and practical AI systems engineering.

## 2. High-Level Architecture

```mermaid
flowchart TD
    A[Voice Input] --> D[Command Processing]
    B[Text Input] --> D
    C[Visual Input] --> V[Vision Modules]

    D --> E[Intent Recognition]
    D --> F[Context Management]

    E --> G[Local LLM]
    E --> H[Task Planner]
    E --> I[Direct Commands]

    H --> J[Dependency Engine]
    J --> K[User Confirmation]
    K --> L[Sequential Executor]
    L --> M[Windows Execution Adapter]
    M --> N[Result Verification]
    N --> O[Failure Recovery]

    G --> P[Response Engine]
    I --> P
    N --> P
    O --> P
    V --> P

    P --> Q[Voice Output]
    P --> R[Premium GUI]
```

This diagram describes the high-level architecture.
Some module connections remain experimental.

## 3. Voice Intelligence

The voice pipeline combines:

- Vosk for offline wake-word recognition.
- Adaptive microphone energy detection.
- Google Speech Recognition for speech-to-text.
- Edge TTS for emotional voice responses.
- Cooperative cancellation for audio operations.

```mermaid
flowchart LR
    A[Microphone] --> B[Wake Word]
    B --> C[Adaptive Listener]
    C --> D[Speech Recognition]
    D --> E[Command Processing]
    E --> F[Response]
    F --> G[Text to Speech]
```

## 4. Local Language Model

BUJJI uses Llama 3.2 3B through Ollama.

Common deterministic commands can be handled
without language model inference.

General questions are processed using the
local language model.

This approach reduces unnecessary inference
and compulsory cloud API costs.

## 5. Agentic Intelligence

The agent framework consists of:

- IntentEngine
- ContextEngine
- CentralIntelligence
- TaskPlanner
- DependencyEngine
- ConfirmationEngine
- SequentialExecutor
- WindowsExecutionAdapter
- RecoveryEngine
- AgentController

```mermaid
sequenceDiagram
    participant U as User
    participant P as Planner
    participant C as Confirmation
    participant E as Executor
    participant W as Windows

    U->>P: Multi-step request
    P->>C: Prepared task plan
    C->>U: Request approval
    U->>C: Approve
    C->>E: Approved plan
    E->>W: Execute supported task
    W-->>E: Operation result
    E-->>U: Execution report
```

The current agent supports a restricted set of
application launches and system information queries.

## 6. Memory Architecture

BUJJI separates temporary conversational context
from persistent personal memory.

Short-term context supports follow-up requests.

Persistent memory stores personal facts and
preferences locally.

Personal databases are excluded from the
public source repository.

## 7. Computer Vision

The vision subsystem contains modules for:

- Screen capture.
- Application awareness.
- Visual analysis.
- Camera access.
- Object detection.

Vision operations are intended to run on demand
to reduce resource consumption.

## 8. Desktop Interface

The desktop interface uses PySide6.

Major components include:

- Premium main window.
- Animated intelligence orb.
- Live voice worker.
- Floating assistant.
- System tray controller.
- System information panel.
- Agenda panel.
- Agent dashboard.

Background workers are used for operations
that could otherwise block the GUI.

## 9. Security and Execution Safety

The agent framework implements:

- Explicit plan approval.
- Approval expiration.
- Restricted supported operations.
- Sequential task dependencies.
- Stop-on-failure execution.
- Failure recovery suggestions.

These mechanisms are not a complete security
sandbox. Comprehensive security testing remains
future work.

## 10. Performance Design

BUJJI uses several lightweight design strategies:

- Lazy backend initialization.
- Direct handling of common commands.
- Limited conversation display history.
- Reduced standby animation.
- On-demand vision processing.
- Single-instance protection.

Performance improvements require reproducible
benchmarking before quantitative claims are made.

## 11. Engineering Challenges

Development addressed several practical problems:

- Incorrect natural-language command routing.
- Blocking microphone operations.
- Excessive microphone calibration thresholds.
- GUI thread responsiveness.
- Application shutdown coordination.
- Duplicate application instances.
- Verification of desktop operations.
- Windows executable packaging.

## 12. Current Limitations

- Windows-specific implementation.
- Restricted agent operation support.
- Internet dependency for selected services.
- External AI models require separate installation.
- Full clean-machine installation is not verified.
- Some module integrations remain experimental.
- Comprehensive performance testing is pending.

## 13. Future Research Directions

- Real-time multimodal interaction.
- Efficient local language model inference.
- Semantic memory retrieval.
- Reliable agent execution verification.
- Privacy-aware desktop automation.

## Author

Bhuvan Ram

Independent AI Systems Engineering Project
