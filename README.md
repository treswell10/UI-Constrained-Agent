# UI-Constrained Agent (Flask + Azure OpenAI)

A task assistant where the **UI constrains the agent** (no free-form chat). The agent returns structured JSON and the UI renders it via fixed components.

## What this demo proves

- **120-character agent responses** (enforced in UI + backend)
- **UI-only rendering** (status, confidence meter, buttons, panels)
- **Partial task completion** (visible intermediate state + partial data)
- **User correction** without restarting
- **Visible confidence/uncertainty**

## Run locally

1. Install dependencies
   ```bash
   pip install -r requirements.txt
   ```

2. Ensure `.env` exists with:
   - `AZURE_OPENAI_ENDPOINT`
   - `AZURE_OPENAI_KEY`
   - `MODEL`
   - `TEMPERATURE`
   - `MAX_TOKENS`

3. Start server
   ```bash
   python app.py
   ```

4. Open

   `http://localhost:5000`

## How the UI constrains the agent

- **Agent cannot “chat freely”**: it must return JSON `{message, needs_input, confidence, partial_data, options}`.
- The UI renders:
  - **Status** (Ready / Working / Waiting / Done / Error)
  - **Confidence meter** (0–100%)
  - **Message bubbles** (agent/user/correction)
  - **Partial data panel** (key-value progress)
  - **Option buttons** (click-to-fill)
- **120 chars enforced**:
  - HTML input `maxlength=120`
  - Backend truncates agent `message` to 120

## UI vs Agent vs Memory state model (required)

```
UI (browser)
  - renders fixed components
  - never renders raw model output as HTML
       │
       │ POST /api/agent (JSON)
       ▼
Agent (Flask)
  - calls Azure OpenAI
  - parses/extracts JSON
  - enforces 120-char message
       │
       ▼
Memory (Flask session)
  - task_state (idle/in_progress/awaiting_input/completed/error)
  - partial_data (collected fields)
  - task_history (log)
  - confidence (latest)
```

## Partial completion + correction (how to use)

- Start a multi-step task: `Help me plan a vacation`
- Provide destination, then dates
- Watch **partial_data** fill in
- If the agent misunderstands, click **Correct Agent** (enters correction mode), then type your correction and send it

## Failure scenario + recovery (required)

**Scenario**: User wants travel info, agent assumes booking.

- Agent asks booking-specific question.
- User clicks **Correct Agent** and says “Info only, no booking”.
- System keeps `partial_data` and continues from the same task.
- Confidence can drop after correction to reflect uncertainty.

## What breaks if this is plain text chat (required)

- **Character limit**: plain chat often violates strict 120 chars.
- **State clarity**: no explicit “Working/Waiting/Done”.
- **Partial progress**: user must scroll/remember what’s collected.
- **Correction semantics**: corrections look like normal messages (easy to lose intent).
- **Safe rendering**: plain chat often renders arbitrary text; this UI only renders predefined components.

## Screenshots to include (required)

Create `screenshots/` and add:

- `initial_state.png`
- `in_progress.png`
- `awaiting_input.png`
- `partial_data.png`
- `correction_flow.png`
- `completed_state.png`
- `error_state.png`
- `char_limit.png`

