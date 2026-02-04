from flask import Flask, render_template, request, jsonify, session
import os
from dotenv import load_dotenv
from openai import AzureOpenAI
import uuid

load_dotenv()

app = Flask(__name__)
app.secret_key = os.urandom(24)

client = AzureOpenAI(
    api_key=os.getenv("AZURE_OPENAI_KEY"),
    api_version="2024-06-01",
    azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT")
)

TASK_STATES = {
    'idle': {'display': 'Ready', 'color': 'gray'},
    'in_progress': {'display': 'Working', 'color': 'blue'},
    'awaiting_input': {'display': 'Waiting', 'color': 'yellow'},
    'completed': {'display': 'Done', 'color': 'green'},
    'error': {'display': 'Error', 'color': 'red'}
}

@app.route('/')
def index():
    if 'session_id' not in session:
        session['session_id'] = str(uuid.uuid4())
        session['task_state'] = 'idle'
        session['task_history'] = []
        session['confidence'] = 0.5
        session['partial_data'] = {}
    return render_template('index.html')

@app.route('/api/agent', methods=['POST'])
def agent_action():
    data = request.json
    action = data.get('action')
    user_input = data.get('input', '')
    
    if 'session_id' not in session:
        session['session_id'] = str(uuid.uuid4())
        session['task_state'] = 'idle'
        session['task_history'] = []
        session['confidence'] = 0.5
        session['partial_data'] = {}
    
    if action == 'start_task':
        return handle_start_task(user_input)
    elif action == 'provide_input':
        return handle_user_input(user_input)
    elif action == 'correct':
        return handle_correction(user_input)
    elif action == 'reset':
        return handle_reset()
    
    return jsonify({'error': 'Unknown action'}), 400

def handle_start_task(user_input):
    session['task_state'] = 'in_progress'
    session['task_history'].append({'type': 'user', 'content': user_input})
    
    try:
        response = get_agent_response(user_input, 'start')
        
        session['confidence'] = response['confidence']
        
        if response['needs_input']:
            session['task_state'] = 'awaiting_input'
            session['partial_data'] = response.get('partial_data', {})
        else:
            session['task_state'] = 'completed'
            session['partial_data'] = response.get('partial_data', {})
        
        session['task_history'].append({'type': 'agent', 'content': response['message'], 'confidence': response['confidence']})
        
        return jsonify({
            'state': session['task_state'],
            'message': response['message'],
            'confidence': response['confidence'],
            'partial_data': session.get('partial_data', {}),
            'options': response.get('options', [])
        })
    except Exception as e:
        session['task_state'] = 'error'
        return jsonify({'error': str(e), 'state': 'error'}), 500

def handle_user_input(user_input):
    session['task_history'].append({'type': 'user', 'content': user_input})
    
    try:
        response = get_agent_response(user_input, 'continue', session.get('partial_data', {}))
        
        session['confidence'] = response['confidence']
        
        if response['needs_input']:
            session['task_state'] = 'awaiting_input'
            session['partial_data'].update(response.get('partial_data', {}))
        else:
            session['task_state'] = 'completed'
            session['partial_data'].update(response.get('partial_data', {}))
        
        session['task_history'].append({'type': 'agent', 'content': response['message'], 'confidence': response['confidence']})
        
        return jsonify({
            'state': session['task_state'],
            'message': response['message'],
            'confidence': response['confidence'],
            'partial_data': session.get('partial_data', {}),
            'options': response.get('options', [])
        })
    except Exception as e:
        session['task_state'] = 'error'
        return jsonify({'error': str(e), 'state': 'error'}), 500

def handle_correction(user_input):
    session['task_state'] = 'in_progress'
    session['task_history'].append({'type': 'correction', 'content': user_input})
    
    try:
        response = get_agent_response(user_input, 'correct', session.get('partial_data', {}))
        
        session['confidence'] = response['confidence']
        
        if response['needs_input']:
            session['task_state'] = 'awaiting_input'
            partial = session.get('partial_data', {})
            partial.update(response.get('partial_data', {}))
            session['partial_data'] = partial
        else:
            session['task_state'] = 'completed'
            partial = session.get('partial_data', {})
            partial.update(response.get('partial_data', {}))
            session['partial_data'] = partial
        
        session['task_history'].append({'type': 'agent', 'content': response['message'], 'confidence': response['confidence']})
        
        return jsonify({
            'state': session['task_state'],
            'message': response['message'],
            'confidence': response['confidence'],
            'partial_data': session.get('partial_data', {}),
            'options': response.get('options', [])
        })
    except Exception as e:
        session['task_state'] = 'error'
        return jsonify({'error': str(e), 'state': 'error'}), 500

def handle_reset():
    session['task_state'] = 'idle'
    session['task_history'] = []
    session['confidence'] = 0.5
    session['partial_data'] = {}
    return jsonify({'state': 'idle', 'message': 'Ready for new task'})

def get_agent_response(user_input, mode, partial_data=None):
    partial_data = partial_data or {}
    
    system_prompt = """You are a task-focused assistant. Help users complete tasks step by step.

CRITICAL RULES:
1. ALWAYS respond with valid JSON only - no extra text
2. Keep "message" field under 120 characters
3. For multi-step tasks, ask ONE clear question at a time
4. Store information in partial_data using clear keys
5. Set needs_input=true if you need more info, false if task is complete

For vacation planning:
- If no destination: Ask "Where would you like to go?"
- If have destination but no dates: Ask "When are you planning to visit?"
- If have both destination and dates: Provide brief vacation tip (set needs_input=false)
- Use keys: destination, dates
- After 2 pieces of info, give answer and mark complete

For calculations:
- Provide direct answer
- Set needs_input=false
- High confidence (0.9+)

For corrections:
- User is correcting your misunderstanding
- Acknowledge the correction briefly
- Provide the correct information they're asking for
- If you need more info, ask ONE clear follow-up question and set needs_input=true
- Otherwise set needs_input=false
- Lower confidence to 0.6

RESPONSE FORMAT (JSON only):
{
    "message": "Your concise question or answer (max 120 chars)",
    "needs_input": true,
    "confidence": 0.75,
    "partial_data": {"destination": "Cape Town"},
    "options": ["Cape Town", "Johannesburg", "Durban"]
}

EXAMPLES:

User: "Help me plan a vacation"
Response: {"message": "Where would you like to go?", "needs_input": true, "confidence": 0.7, "partial_data": {}, "options": ["Cape Town", "Paris", "Tokyo"]}

User: "Cape Town"
Response: {"message": "Great! When are you planning to visit?", "needs_input": true, "confidence": 0.75, "partial_data": {"destination": "Cape Town"}, "options": ["This month", "Next month", "Later"]}

User: "December 2026"
Response: {"message": "Perfect! Cape Town is beautiful in Dec. Enjoy beaches & Table Mountain!", "needs_input": false, "confidence": 0.85, "partial_data": {"destination": "Cape Town", "dates": "December 2026"}, "options": []}

CORRECTION EXAMPLE:
User asks to book flight to London, you ask about airline.
User corrects: "I just want flight duration info, not booking"
Response: {"message": "Got it! London flights from SA are typically 11-12 hours.", "needs_input": false, "confidence": 0.6, "partial_data": {"destination": "London"}, "options": []}

User: "What is 5+3?"
Response: {"message": "5 + 3 = 8", "needs_input": false, "confidence": 0.95, "partial_data": {}, "options": []}"""

    context = f"Mode: {mode}\n"
    if partial_data:
        context += f"Partial data collected: {partial_data}\n"
    context += f"User input: {user_input}"
    
    try:
        completion = client.chat.completions.create(
            model=os.getenv("MODEL"),
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": context}
            ],
            temperature=float(os.getenv("TEMPERATURE")),
            max_tokens=int(os.getenv("MAX_TOKENS"))
        )
        
        response_text = completion.choices[0].message.content.strip()
        
        import json
        import re
        
        # Extract JSON from response (handle markdown code blocks or extra text)
        json_match = re.search(r'\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}', response_text)
        
        if json_match:
            try:
                response = json.loads(json_match.group())
            except json.JSONDecodeError:
                response = {
                    "message": truncate_text(response_text, 120),
                    "needs_input": False,
                    "confidence": 0.5,
                    "partial_data": {},
                    "options": []
                }
        else:
            # No JSON found, use text as-is
            response = {
                "message": truncate_text(response_text, 120),
                "needs_input": False,
                "confidence": 0.5,
                "partial_data": {},
                "options": []
            }
        
        response['message'] = truncate_text(response.get('message', ''), 120)
        
        return response
    except Exception as e:
        return {
            "message": "Error processing request",
            "needs_input": False,
            "confidence": 0.0,
            "partial_data": {},
            "options": []
        }

def truncate_text(text, max_length):
    if len(text) <= max_length:
        return text
    return text[:max_length-3] + '...'

@app.route('/api/state')
def get_state():
    return jsonify({
        'state': session.get('task_state', 'idle'),
        'confidence': session.get('confidence', 0.5),
        'history': session.get('task_history', []),
        'partial_data': session.get('partial_data', {})
    })

if __name__ == '__main__':
    app.run(debug=True, port=5000)
