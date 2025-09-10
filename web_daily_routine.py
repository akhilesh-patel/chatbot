from flask import Flask, render_template, request, jsonify, session
import requests
import json
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'daily_routine_secret_key_2024'

app.config['SESSION_COOKIE_SECURE'] = False
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'

class WebDailyRoutineChatbot:
    def __init__(self):
        self.ollama_url = "http://localhost:11434/api/generate"
        
    def _call_ollama(self, prompt: str) -> str:
        """Call Ollama API for response"""
        try:
            payload = {
                "model": "llama3.1",
                "prompt": prompt,
                "stream": False,
                "temperature": 0.7
            }
            
            response = requests.post(self.ollama_url, json=payload, timeout=10)
            if response.status_code == 200:
                return response.json().get('response', '').strip()
            else:
                return "Sorry, I'm having trouble connecting right now."
        except Exception as e:
            print(f"⚠️  Ollama error: {e}")
            return "Sorry, I'm having technical difficulties."
    
    def get_response(self, user_message: str, conversation_history: list = None) -> str:
        """Get a conversational response about daily routines"""
        
        if conversation_history is None:
            conversation_history = []
        
        # Create context-aware prompt
        current_time = datetime.now().strftime("%H:%M")
        current_day = datetime.now().strftime("%A")
        
        # Build conversation context
        context = ""
        if conversation_history:
            context = "\n".join([f"{msg['role']}: {msg['content']}" for msg in conversation_history[-6:]])
        
        prompt = f"""You are a friendly daily routine assistant. You help people with their daily schedules, routines, and lifestyle tips. 

Current time: {current_time} on {current_day}

{context}

User: {user_message}

Assistant: Let me help you with that! I'm here to chat about daily routines, schedules, productivity tips, and lifestyle advice. What would you like to discuss?

Please respond naturally and conversationally, as if you're a helpful friend. Keep responses friendly and practical."""
        
        return self._call_ollama(prompt)
    
    def get_morning_tips(self) -> str:
        """Get morning routine suggestions"""
        prompt = """You are a lifestyle coach. Provide 5 practical morning routine suggestions that can help people start their day better. 

Keep it friendly and actionable. Include tips for:
- Waking up early
- Exercise/movement
- Healthy breakfast
- Mental preparation
- Time management

Format as a friendly list with emojis."""
        
        return self._call_ollama(prompt)
    
    def get_productivity_tips(self) -> str:
        """Get productivity tips"""
        prompt = """You are a productivity expert. Share 3-4 practical productivity tips for daily work and life. 

Focus on:
- Time management
- Focus techniques
- Work-life balance
- Energy management

Make it conversational and actionable."""
        
        return self._call_ollama(prompt)
    
    def get_meal_advice(self) -> str:
        """Get meal planning advice"""
        prompt = """You are a nutrition and meal planning expert. Provide friendly advice on meal planning and healthy eating habits.

Include tips for:
- Weekly meal prep
- Healthy breakfast ideas
- Quick lunch options
- Dinner planning
- Snack suggestions

Keep it practical and easy to follow."""
        
        return self._call_ollama(prompt)

chatbot = WebDailyRoutineChatbot()

@app.route('/')
def index():
    """Main chat interface"""
    return render_template('daily_routine.html')

@app.route('/api/chat', methods=['POST'])
def chat():
    """Handle chat messages"""
    data = request.get_json()
    message = data.get('message', '').strip()
    
    if not message:
        return jsonify({"message": "Please enter a message.", "type": "bot"})
    
    # Initialize session if needed
    if 'conversation' not in session:
        session['conversation'] = []
    
    # Add user message to conversation
    session['conversation'].append({"role": "user", "content": message})
    
    # Check for special commands
    if message.lower() == 'morning':
        response_text = chatbot.get_morning_tips()
    elif message.lower() == 'productivity':
        response_text = chatbot.get_productivity_tips()
    elif message.lower() == 'meals':
        response_text = chatbot.get_meal_advice()
    elif message.lower() in ['quit', 'exit', 'bye']:
        response_text = "Thanks for chatting! Have a great day ahead! 👋"
        session['conversation'] = []
    else:
        # Get regular response
        response_text = chatbot.get_response(message, session['conversation'])
    
    # Add bot response to conversation
    session['conversation'].append({"role": "assistant", "content": response_text})
    
    # Keep conversation manageable (last 20 messages)
    if len(session['conversation']) > 20:
        session['conversation'] = session['conversation'][-20:]
    
    return jsonify({
        "message": response_text,
        "type": "bot"
    })

@app.route('/api/reset', methods=['POST'])
def reset():
    """Reset conversation"""
    session['conversation'] = []
    return jsonify({"message": "Conversation reset successfully"})

@app.route('/api/status', methods=['GET'])
def status():
    """Get current status"""
    return jsonify({
        "conversation_length": len(session.get('conversation', [])),
        "status": "active"
    })

@app.route('/test')
def test():
    """Test endpoint"""
    return jsonify({
        "message": "Daily Routine Chatbot is working!",
        "status": "ok"
    })

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5001)
