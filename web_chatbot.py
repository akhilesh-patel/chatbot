#!/usr/bin/env python3
"""
Web-based PHQ-9 Chatbot with Simple UI
Flask application with chat interface
"""

from flask import Flask, render_template, request, jsonify, session
import json
import requests
import re
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'phq9_chatbot_secret_key'
app.config['SESSION_COOKIE_SECURE'] = False  # Allow HTTP for development
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'

class WebPHQ9Chatbot:
    def __init__(self):
        self.ollama_url = "http://localhost:11434/api/generate"
        
        # PHQ-9 Questions in English, Hindi, and Hinglish
        self.phq9_questions = {
            'english': [
                "Little interest or pleasure in doing things",
                "Feeling down, depressed, or hopeless", 
                "Trouble falling/staying asleep, or sleeping too much",
                "Feeling tired or having little energy",
                "Poor appetite or overeating",
                "Feeling bad about yourself",
                "Trouble concentrating on things",
                "Moving or speaking slowly/being restless",
                "Thoughts of being better off dead or hurting yourself"
            ],
            'hindi': [
                "चीजों में रुचि या आनंद न आना",
                "उदास, निराश या निराशाजनक महसूस करना",
                "नींद न आना या बहुत ज्यादा सोना",
                "थकान या ऊर्जा की कमी महसूस करना",
                "भूख कम लगना या बहुत ज्यादा खाना",
                "खुद के बारे में बुरा महसूस करना",
                "चीजों पर ध्यान केंद्रित करने में परेशानी",
                "धीरे चलना/बोलना या बेचैन रहना",
                "मरने या खुद को नुकसान पहुंचाने के विचार"
            ],
            'hinglish': [
                "cheejon mein interest ya pleasure nahi aa raha hai",
                "udaas, nirash ya hopeless feel kar rahe ho",
                "neend nahi aa rahi ya bahut zyada so rahe ho",
                "thakaan ya energy ki kami feel kar rahe ho",
                "bhookh kam lag rahi hai ya bahut zyada kha rahe ho",
                "khud ke baare mein bura feel kar rahe ho",
                "cheejon par dhyan concentrate karne mein problem aa rahi hai",
                "dheere chal rahe ho/bol rahe ho ya restless ho",
                "marne ya khud ko nuksan pahunchane ke vichar aa rahe hain"
            ]
        }
        
        # Scoring patterns for fallback (English, Hindi, and Hinglish)
        self.scoring_patterns = {
            0: [
                # English
                r'\b(no|never|not at all|zero|0)\b',
                r'\b(not|nope|nah)\b',
                # Hindi
                r'\b(नहीं|नहीं होता|नहीं है|बिल्कुल नहीं)\b',
                # Hinglish
                r'\b(nahi|nahi hai|bilkul nahi|kabhi nahi|kuch nahi|koi nahi)\b',
                r'\b(mujhe nahi|main nahi|mera nahi|meri nahi)\b',
                r'\b(need nahi aati|bhookh nahi lagti|energy nahi hai|interest nahi hai)\b',
                r'\b(concentrate nahi ho pata|sleep nahi aati|tension nahi hai|problem nahi hai)\b'
            ],
            1: [
                # English
                r'\b(sometimes|several days|1|one|rarely|occasionally)\b',
                # Hindi
                r'\b(कभी कभी|कुछ दिन|थोड़ा|कम)\b',
                # Hinglish
                r'\b(kabhi kabhi|kuch din|thoda|kam)\b',
                r'\b(mujhe kabhi kabhi|main kabhi kabhi|mera kabhi kabhi)\b',
                r'\b(need kabhi kabhi aati|bhookh kabhi kabhi lagti|energy kabhi kabhi hai)\b',
                r'\b(concentrate kabhi kabhi ho pata|sleep kabhi kabhi aati)\b'
            ],
            2: [
                # English
                r'\b(often|more than half|2|two|usually|mostly)\b',
                # Hindi
                r'\b(अक्सर|आधे से ज्यादा|ज्यादातर|अधिकांश)\b',
                # Hinglish
                r'\b(aksar|aadhe se zyada|zyadatar|adhikansh)\b',
                r'\b(mujhe aksar|main aksar|mera aksar)\b',
                r'\b(need aksar nahi aati|bhookh aksar nahi lagti|energy aksar nahi hai)\b',
                r'\b(concentrate aksar nahi ho pata|sleep aksar nahi aati)\b',
                r'\b(mostly nahi|usually nahi|generally nahi)\b'
            ],
            3: [
                # English
                r'\b(always|every day|3|three|nearly every|almost every)\b',
                # Hindi
                r'\b(हर दिन|लगभग हर दिन|हमेशा|रोज़)\b',
                # Hinglish
                r'\b(har din|lagbhag har din|hamesha|roz)\b',
                r'\b(mujhe har din|main har din|mera har din)\b',
                r'\b(need har din nahi aati|bhookh har din nahi lagti|energy har din nahi hai)\b',
                r'\b(concentrate har din nahi ho pata|sleep har din nahi aati)\b',
                r'\b(always nahi|every time nahi|constantly nahi)\b',
                r'\b(mujhe need nhi aati hai|mujhe bhookh nhi lagti|mujhe energy nhi hai)\b',
                r'\b(main concentrate nahi kar pata|mujhe sleep nahi aati|mujhe tension hai)\b'
            ]
        }

    def _call_ollama(self, prompt: str) -> str:
        """Call Ollama API for response"""
        try:
            payload = {
                "model": "llama3.1",
                "prompt": prompt,
                "stream": False,
                "temperature": 0.0
            }
            
            response = requests.post(self.ollama_url, json=payload, timeout=10)
            if response.status_code == 200:
                return response.json().get('response', '').strip()
            else:
                return ""
        except Exception as e:
            print(f"⚠️  Ollama error: {e}")
            return ""

    def _score_with_ollama(self, question: str, answer: str) -> int:
        """Score user answer using Ollama"""
        prompt = f"""
You are a mental health assessment expert. Score the user's response to this PHQ-9 question on a scale of 0-3.

Question: "{question}"
User Response: "{answer}"

Scoring Rules:
- 0: Not at all (no symptoms)
- 1: Several days (mild symptoms)
- 2: More than half the days (moderate symptoms) 
- 3: Nearly every day (severe symptoms)

For negative responses like "no", "nahi", "never", "not at all" → Score: 0
For positive responses like "yes", "haan", "always", "every day" → Score: 3

Respond with ONLY the number (0, 1, 2, or 3):
"""
        
        response = self._call_ollama(prompt)
        if response:
            match = re.search(r'\b([0-3])\b', response)
            if match:
                return int(match.group(1))
        
        # Fallback to pattern matching
        return self._fallback_score(answer)

    def _fallback_score(self, answer: str) -> int:
        """Fallback scoring using pattern matching"""
        answer_lower = answer.lower()
        
        for score, patterns in self.scoring_patterns.items():
            for pattern in patterns:
                if re.search(pattern, answer_lower):
                    return score
        
        return 1

    def generate_results(self, name: str, scores: list, language: str = 'english') -> dict:
        """Generate assessment results"""
        total_score = sum(scores)
        
        # Interpretation based on language
        if language == 'hindi':
            if total_score <= 4:
                interpretation = "न्यूनतम अवसाद"
                recommendation = "निगरानी जारी रखें, उपचार की आवश्यकता नहीं"
            elif total_score <= 9:
                interpretation = "हल्का अवसाद"
                recommendation = "स्वास्थ्य सेवा प्रदाता से बात करने पर विचार करें"
            elif total_score <= 14:
                interpretation = "मध्यम अवसाद"
                recommendation = "पेशेवर मदद लें"
            elif total_score <= 19:
                interpretation = "मध्यम से गंभीर अवसाद"
                recommendation = "तत्काल पेशेवर मदद की सिफारिश"
            else:
                interpretation = "गंभीर अवसाद"
                recommendation = "तत्काल पेशेवर मदद की आवश्यकता"
        elif language == 'hinglish':
            if total_score <= 4:
                interpretation = "Minimal depression"
                recommendation = "Monitoring continue karein, treatment ki zarurat nahi hai"
            elif total_score <= 9:
                interpretation = "Mild depression"
                recommendation = "Healthcare provider se baat karne par vichar karein"
            elif total_score <= 14:
                interpretation = "Moderate depression"
                recommendation = "Professional help lein"
            elif total_score <= 19:
                interpretation = "Moderately severe depression"
                recommendation = "Immediate professional help ki recommendation"
            else:
                interpretation = "Severe depression"
                recommendation = "Urgent professional help ki zarurat hai"
        else:
            if total_score <= 4:
                interpretation = "Minimal depression"
                recommendation = "Continue monitoring, no treatment needed"
            elif total_score <= 9:
                interpretation = "Mild depression"
                recommendation = "Consider talking to a healthcare provider"
            elif total_score <= 14:
                interpretation = "Moderate depression"
                recommendation = "Seek professional help"
            elif total_score <= 19:
                interpretation = "Moderately severe depression"
                recommendation = "Immediate professional help recommended"
            else:
                interpretation = "Severe depression"
                recommendation = "Urgent professional help needed"
        
        return {
            "name": name,
            "scores": scores,
            "total_score": total_score,
            "interpretation": interpretation,
            "recommendation": recommendation,
            "language": language,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }

def extract_name_from_message(message: str, language: str) -> str:
    """Extract name from user message"""
    message_lower = message.lower().strip()
    
    # Common name patterns
    name_patterns = [
        r'\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\b',  # English names
        r'मेरा नाम ([^\s]+)',  # Hindi: मेरा नाम अखिलेश
        r'मैं ([^\s]+)',  # Hindi: मैं अखिलेश
        r'my name is ([^\s]+)',  # English: my name is akhilesh
        r'i am ([^\s]+)',  # English: i am akhilesh
        r'mera naam ([^\s]+)',  # Hinglish: mera naam akhilesh
        r'main ([^\s]+)',  # Hinglish: main akhilesh
    ]
    
    for pattern in name_patterns:
        match = re.search(pattern, message, re.IGNORECASE)
        if match:
            return match.group(1).title()
    
    # If no name found, use first word or default
    words = message.split()
    if words:
        return words[0].title()
    
    return "Friend"

# Initialize chatbot
chatbot = WebPHQ9Chatbot()

@app.route('/')
def index():
    """Main page"""
    return render_template('index.html')

@app.route('/debug')
def debug():
    """Debug page"""
    return render_template('debug.html')

@app.route('/test')
def test():
    """Test endpoint"""
    return jsonify({"status": "ok", "message": "Server is working"})

@app.route('/api/chat', methods=['POST'])
def chat():
    """Handle chat messages"""
    data = request.get_json()
    message = data.get('message', '').strip()
    
    if not message:
        return jsonify({"error": "No message provided"})
    
    # Initialize session if needed
    if 'state' not in session:
        session['state'] = 'greeting'
        session['language'] = ''
        session['name'] = ''
        session['current_question'] = 0
        session['scores'] = []
        print(f"DEBUG: New session initialized, state: {session['state']}")
    
    print(f"DEBUG: Current session state: {session['state']}, message: '{message}'")
    
    response = {"message": "", "type": "bot"}
    
    if session['state'] == 'greeting':
        # Auto-detect language and extract name
        message_lower = message.lower().strip()
        print(f"DEBUG: Greeting - message: '{message}', lower: '{message_lower}'")
        
        # Auto-detect language
        hindi_words = ['नमस्ते', 'हैलो', 'कैसे', 'क्या', 'मेरा', 'मैं', 'हूं', 'है', 'हैं', 'कर', 'रहा', 'रही', 'हैं']
        hinglish_words = ['namaste', 'kaise', 'kya', 'mera', 'main', 'hun', 'hai', 'hain', 'kar', 'raha', 'rahi']
        
        hindi_count = sum(1 for word in hindi_words if word in message_lower)
        hinglish_count = sum(1 for word in hinglish_words if word in message_lower)
        
        if hindi_count > 0:
            session['language'] = 'hindi'
        elif hinglish_count > 0:
            session['language'] = 'hinglish'
        else:
            session['language'] = 'english'
        
        # Extract name from response
        name = extract_name_from_message(message, session['language'])
        session['name'] = name
        
        print(f"DEBUG: Detected language: {session['language']}, name: {session['name']}")
        
        # Start assessment based on detected language
        if session['language'] == 'hindi':
            response["message"] = f"नमस्ते {session['name']}! आप कैसे हैं? चलिए आपका मानसिक स्वास्थ्य मूल्यांकन करते हैं।\n\nसवाल 1/9: पिछले 2 हफ्तों में, क्या आपको चीजों में रुचि या आनंद नहीं आ रहा है?"
        elif session['language'] == 'hinglish':
            response["message"] = f"Namaste {session['name']}! Kaise ho? Chaliye aapka mental health check karte hain.\n\nQuestion 1/9: Pichle 2 hafton mein, kya aapko cheejon mein interest ya pleasure nahi aa raha hai?"
        else:
            response["message"] = f"Hello {session['name']}! How are you doing? Let's do a quick mental health check.\n\nQuestion 1/9: Over the last 2 weeks, have you had little interest or pleasure in doing things?"
        
        session['state'] = 'assessment'
    

        
    elif session['state'] == 'assessment':
        if session['current_question'] < 9:
            # Get current question in selected language
            questions = chatbot.phq9_questions[session['language']]
            question = questions[session['current_question']]
            
            # Check if user is responding in a different language and update if needed
            message_lower = message.lower().strip()
            hindi_words = ['हाँ', 'नहीं', 'है', 'हूं', 'कर', 'रहा', 'रही', 'हैं', 'में', 'का', 'की', 'के']
            hinglish_words = ['haa', 'nahi', 'hai', 'hun', 'kar', 'raha', 'rahi', 'hain', 'mein', 'ka', 'ki', 'ke', 'saud', 'aisa', 'ho', 'rha']
            
            hindi_count = sum(1 for word in hindi_words if word in message_lower)
            hinglish_count = sum(1 for word in hinglish_words if word in message_lower)
            
            # Update language if user is responding in different language
            if hindi_count > 0 and session['language'] != 'hindi':
                session['language'] = 'hindi'
                print(f"DEBUG: Language switched to Hindi during assessment")
            elif hinglish_count > 0 and session['language'] != 'hinglish':
                session['language'] = 'hinglish'
                print(f"DEBUG: Language switched to Hinglish during assessment")
            
            # Score the answer
            score = chatbot._score_with_ollama(question, message)
            session['scores'].append(score)
            
            # Check for crisis (question 9 with high score)
            if session['current_question'] == 8 and score >= 2:
                if session['language'] == 'hindi':
                    response["message"] = "🚨 संकट चेतावनी: मुझे आपकी सुरक्षा की चिंता है। कृपया तुरंत किसी संकट हेल्पलाइन पर कॉल करें:\n• राष्ट्रीय आत्महत्या रोकथाम हेल्पलाइन: 988\n• क्राइसिस टेक्स्ट लाइन: HOME को 741741 पर टेक्स्ट करें\n• आपातकालीन सेवाएं: 911\n\nआप अकेले नहीं हैं। मदद 24/7 उपलब्ध है।"
                elif session['language'] == 'hinglish':
                    response["message"] = "🚨 Crisis Alert: Mujhe aapki safety ki chinta hai. Please turant kisi crisis helpline par call karein:\n• National Suicide Prevention Helpline: 988\n• Crisis Text Line: HOME ko 741741 par text karein\n• Emergency Services: 911\n\nAap akele nahi hain. Help 24/7 available hai."
                else:
                    response["message"] = "🚨 CRISIS ALERT: I'm concerned about your safety. Please call a crisis helpline immediately:\n• National Suicide Prevention Lifeline: 988\n• Crisis Text Line: Text HOME to 741741\n• Emergency Services: 911\n\nYou are not alone. Help is available 24/7."
                response["crisis"] = True
            
            session['current_question'] += 1
            
            if session['current_question'] < 9:
                # Get questions in the updated language
                questions = chatbot.phq9_questions[session['language']]
                next_question = questions[session['current_question']]
                
                if session['language'] == 'hindi':
                    response["message"] = f"पिछले 2 हफ्तों में, {next_question.lower()}?"
                elif session['language'] == 'hinglish':
                    response["message"] = f"Pichle 2 hafton mein, {next_question}?"
                else:
                    response["message"] = f"Over the last 2 weeks, {next_question.lower()}?"
            else:
                # Assessment complete
                results = chatbot.generate_results(session['name'], session['scores'], session['language'])
                if session['language'] == 'hindi':
                    response["message"] = f"🎉 मूल्यांकन पूरा हुआ!\n\n📋 परिणाम:\nकुल स्कोर: {results['total_score']}/27\nव्याख्या: {results['interpretation']}\nसिफारिश: {results['recommendation']}\n\nनया मूल्यांकन शुरू करने के लिए कुछ भी लिखें।"
                elif session['language'] == 'hinglish':
                    response["message"] = f"🎉 Assessment complete ho gaya!\n\n📋 Results:\nTotal Score: {results['total_score']}/27\nInterpretation: {results['interpretation']}\nRecommendation: {results['recommendation']}\n\nNaya assessment start karne ke liye kuch bhi likhein।"
                else:
                    response["message"] = f"🎉 Assessment Complete!\n\n📋 Results:\nTotal Score: {results['total_score']}/27\nInterpretation: {results['interpretation']}\nRecommendation: {results['recommendation']}\n\nType anything to start a new assessment."
                response["results"] = results
                session['state'] = 'complete'
        else:
            response["message"] = "Assessment already completed. Refresh the page to start a new assessment."
    
    elif session['state'] == 'complete':
        # Reset session and start new assessment
        session.clear()
        session['state'] = 'greeting'
        session['language'] = ''
        session['name'] = ''
        session['current_question'] = 0
        session['scores'] = []
        
        # Auto-detect language and extract name from new message
        message_lower = message.lower().strip()
        
        # Auto-detect language
        hindi_words = ['नमस्ते', 'हैलो', 'कैसे', 'क्या', 'मेरा', 'मैं', 'हूं', 'है', 'हैं', 'कर', 'रहा', 'रही', 'हैं']
        hinglish_words = ['namaste', 'kaise', 'kya', 'mera', 'main', 'hun', 'hai', 'hain', 'kar', 'raha', 'rahi']
        
        hindi_count = sum(1 for word in hindi_words if word in message_lower)
        hinglish_count = sum(1 for word in hinglish_words if word in message_lower)
        
        if hindi_count > 0:
            session['language'] = 'hindi'
        elif hinglish_count > 0:
            session['language'] = 'hinglish'
        else:
            session['language'] = 'english'
        
        # Extract name from response
        name = extract_name_from_message(message, session['language'])
        session['name'] = name
        
        print(f"DEBUG: New assessment - Detected language: {session['language']}, name: {session['name']}")
        
        # Start assessment based on detected language
        if session['language'] == 'hindi':
            response["message"] = f"नमस्ते {session['name']}! आप कैसे हैं? चलिए आपका मानसिक स्वास्थ्य मूल्यांकन करते हैं।\n\nसवाल 1/9: पिछले 2 हफ्तों में, क्या आपको चीजों में रुचि या आनंद नहीं आ रहा है?"
        elif session['language'] == 'hinglish':
            response["message"] = f"Namaste {session['name']}! Kaise ho? Chaliye aapka mental health check karte hain.\n\nQuestion 1/9: Pichle 2 hafton mein, kya aapko cheejon mein interest ya pleasure nahi aa raha hai?"
        else:
            response["message"] = f"Hello {session['name']}! How are you doing? Let's do a quick mental health check.\n\nQuestion 1/9: Over the last 2 weeks, have you had little interest or pleasure in doing things?"
        
        session['state'] = 'assessment'
    
    return jsonify(response)

@app.route('/api/reset', methods=['POST'])
def reset():
    """Reset assessment"""
    session.clear()
    return jsonify({"message": "Assessment reset successfully"})

@app.route('/api/status', methods=['GET'])
def status():
    """Get current session status"""
    return jsonify({
        "state": session.get('state', 'none'),
        "language": session.get('language', 'none'),
        "name": session.get('name', 'none'),
        "current_question": session.get('current_question', 0),
        "scores": session.get('scores', [])
    })

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
