

## TEST SCENARIOS

Open http://localhost:5000 in your browser and run each test.

### TEST 1: Simple Task - High Confidence ✓

**Purpose**: Verify basic functionality and high confidence display

**Steps**:
1. Refresh browser (or click Reset if needed)
2. Status should show: Gray dot + "Ready"
3. Confidence meter: 50%
4. Type: `What is 15 + 27?`
5. Click "Start Task"
6. Observe spinner briefly
7. Agent responds (e.g., "42" or "15 + 27 = 42")
8. Response length: Count characters - should be ≤120

**Expected Results**:
- ✓ Status changes: Gray → Blue → Green
- ✓ Status text: "Ready" → "Working" → "Done"
- ✓ Agent response under 120 characters
- ✓ Confidence: 80-100% (green portion of meter)
- ✓ No errors in browser console (F12)

**Screenshot**: If this is your first test, capture for `initial_state.png` before clicking

---

### TEST 2: Multi-Step Task - Partial Data ✓

**Purpose**: Verify partial task completion states and data collection

**Steps**:
1. Click "Reset"
2. Type: `Help me plan a vacation`
3. Click "Start Task"
4. Agent asks a question (e.g., "Where to?" or "What destination?")
5. Status should be Yellow + "Waiting"
6. Type: `Cape Town`
7. Click "Provide Input" (button text should have changed)
8. Look for **Partial Data Panel** below message (📋 Partial Information Collected)
9. Should show: `destination → Cape Town` or similar
10. Agent asks next question (e.g., "When?" or "What dates?")
11. Type: `December 2026`
12. Click "Provide Input"
13. Partial data updates to show both destination and dates
14. Agent may ask more questions or provide final answer

**Expected Results**:
- ✓ Status: Yellow "Waiting" between inputs
- ✓ Partial Data Panel appears after first response
- ✓ Partial data accumulates across turns
- ✓ Each agent response ≤120 chars
- ✓ Confidence varies (60-80%)
- ✓ Button text changes: "Start Task" → "Provide Input"
- ✓ State persists across multiple turns

**Screenshots**: 
- Capture `awaiting_input.png` when status is yellow
- Capture `partial_data.png` when data panel shows multiple items

---

### TEST 3: User Correction - Recovery ✓

**Purpose**: Verify correction mechanism preserves context

**Steps**:
1. Click "Reset"
2. Type: `Book me a flight to London`
3. Click "Start Task"
4. Agent might assume immediate booking and ask for airline/date
5. Click "Correct Agent" (enters correction mode)
6. Type: `I just want to know flight duration, not book anything`
7. Click "Send Correction" (or press Enter)
8. Observe yellow correction message bubble
9. Agent acknowledges (e.g., "Got it..." or "Understood...")
10. Check confidence meter - should be lower than before
11. Partial data should still show London destination

**Expected Results**:
- ✓ "Correct Agent" button enabled after first response
- ✓ Correction message shows in yellow bubble
- ✓ Agent adjusts approach
- ✓ Confidence decreases (e.g., 85% → 60%)
- ✓ Previous context (London) preserved
- ✓ Task continues without restart
- ✓ All responses still ≤120 chars

**Screenshot**: Capture `correction_flow.png` showing yellow correction bubble and agent's response

---

### TEST 4: Character Limit - UI Enforcement ✓

**Purpose**: Verify 120-character constraint at UI level

**Steps**:
1. Click in the input field
2. Type or paste a very long sentence (200+ characters):
   ```
   This is a very long message that should be blocked at exactly 120 characters because the UI has a maxlength attribute and also a JavaScript counter that turns red when approaching the limit.
   ```
3. Observe character counter at bottom right
4. Try to type more after 120 characters

**Expected Results**:
- ✓ Input stops at exactly 120 characters
- ✓ Counter shows: "120/120"
- ✓ Counter turns RED when at limit
- ✓ Counter turns YELLOW when >100 chars
- ✓ Cannot type beyond 120
- ✓ Paste is truncated to 120

**Screenshot**: Capture `char_limit.png` showing red counter at 120/120

---

### TEST 5: Completed State ✓

**Purpose**: Verify successful task completion

**Steps**:
1. Click "Reset"
2. Ask a complete question: `What is the capital of France?`
3. Click "Start Task"
4. Agent provides answer

**Expected Results**:
- ✓ Status: Green dot + "Done"
- ✓ Confidence: 90-100% (high certainty)
- ✓ Button text changes to "New Task"
- ✓ Can start new task without clicking Reset

**Screenshot**: Capture `completed_state.png` showing green status

---

### TEST 6: Error Handling ✓

**Purpose**: Verify error recovery

**Option A - Invalid API Key**:
1. Stop the Flask app (terminal: Ctrl+C)
2. Edit `.env` file - change one character in the API key
3. Start app: `python app.py`
4. Try any task
5. Should see red "Error" status
6. Stop app, fix `.env`, restart
7. Click "Reset"
8. Task should work normally

**Option B - Network Simulation** (easier):
1. Disconnect WiFi
2. Try a task
3. Should show error message
4. Reconnect WiFi
5. Click "Reset"
6. Try again - should work

**Expected Results**:
- ✓ Status: Red dot + "Error"
- ✓ Error message displayed
- ✓ "Reset" button available and functional
- ✓ App doesn't crash
- ✓ After fixing and resetting, app works normally

**Screenshot**: Capture `error_state.png` showing red error status

---

