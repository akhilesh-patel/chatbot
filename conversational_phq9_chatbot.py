import requests
import json
import re
from datetime import datetime

class ConversationalPHQ9Chatbot:
    def __init__(self):
        self.ollama_url = "http://localhost:11434/api/generate"
        self.conversation_history = []
        self.assessment_mode = False
        self.current_question = 0
        self.scores = []
        self.user_name = ""
        self.language = "english"
        
        # PHQ-9 Questions in different languages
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
    
    def detect_language(self, message: str) -> str:
        """Detect language from user message"""
        message_lower = message.lower()
        
        hindi_words = ['नमस्ते', 'हैलो', 'कैसे', 'क्या', 'मेरा', 'मैं', 'हूं', 'है', 'हैं', 'कर', 'रहा', 'रही']
        hinglish_words = ['namaste', 'kaise', 'kya', 'mera', 'main', 'hun', 'hai', 'hain', 'kar', 'raha', 'rahi', 'haa', 'nahi']
        
        hindi_count = sum(1 for word in hindi_words if word in message_lower)
        hinglish_count = sum(1 for word in hinglish_words if word in message_lower)
        
        if hindi_count > 0:
            return 'hindi'
        elif hinglish_count > 0:
            return 'hinglish'
        else:
            return 'english'
    
    def extract_name(self, message: str) -> str:
        """Extract name from user message"""
        # Simple name extraction - look for common patterns
        patterns = [
            r"my name is (\w+)",
            r"i am (\w+)",
            r"i'm (\w+)",
            r"call me (\w+)",
            r"(\w+) is my name",
            r"मेरा नाम (\w+) है",
            r"मैं (\w+) हूं",
            r"(\w+) मेरा नाम है"
        ]
        
        for pattern in patterns:
            match = re.search(pattern, message.lower())
            if match:
                return match.group(1).title()
        
        # If no pattern found, try to extract first word that looks like a name
        words = message.split()
        for word in words:
            if len(word) > 2 and word[0].isupper() and word.isalpha():
                return word
        
        return "Friend"
    
    def get_conversational_response(self, message: str) -> str:
        """Get a friendly conversational response"""
        current_time = datetime.now().strftime("%H:%M")
        current_day = datetime.now().strftime("%A")
        
        # Build conversation context
        context = ""
        if len(self.conversation_history) > 1:
            recent_history = self.conversation_history[-6:]
            context = "\n".join([f"{msg['role']}: {msg['content']}" for msg in recent_history[:-1]])
        
        prompt = f"""You are a friendly and caring mental health assistant. You're having a natural conversation with someone who might be feeling down or stressed.

Current time: {current_time} on {current_day}

{context}

User: {message}

Assistant: Be warm, empathetic, and conversational. Show genuine care and interest. If the user seems to be struggling or mentions feeling down, gently suggest that you can help them with a quick mental health check. Keep responses friendly and supportive."""
        
        return self._call_ollama(prompt)
    
    def suggest_assessment(self) -> str:
        """Suggest starting the PHQ-9 assessment"""
        if self.language == 'hindi':
            return "मैं देख रहा हूं कि आप थोड़ा परेशान लग रहे हैं। क्या आप चाहेंगे कि मैं आपकी मदद करूं? मैं आपसे कुछ सरल सवाल पूछ सकता हूं जो आपकी मानसिक स्थिति को समझने में मदद करेंगे। यह बिल्कुल गोपनीय है और केवल 2-3 मिनट लगेंगे।"
        elif self.language == 'hinglish':
            return "Main dekh raha hun ki aap thoda pareshan lag rahe hain. Kya aap chahenge ki main aapki madad karun? Main aapse kuch simple questions puch sakta hun jo aapki mental health ko samajhne mein help karenge. Ye bilkul confidential hai aur sirf 2-3 minute lagega."
        else:
            return "I notice you might be going through a tough time. Would you like me to help you with a quick mental health check? I can ask you a few simple questions that will help us understand how you're feeling. It's completely confidential and will only take 2-3 minutes."
    
    def _score_with_ollama(self, question: str, answer: str) -> int:
        """Score user answer using Ollama"""
        prompt = f"""You are a mental health assessment expert. Score the user's response to this PHQ-9 question on a scale of 0-3.

Question: "{question}"
User Response: "{answer}"

Scoring Rules:
- 0: Not at all (no symptoms)
- 1: Several days (mild symptoms)
- 2: More than half the days (moderate symptoms) 
- 3: Nearly every day (severe symptoms)

For negative responses like "no", "nahi", "never", "not at all" → Score: 0
For positive responses like "yes", "haan", "always", "every day" → Score: 3

Respond with ONLY the number (0, 1, 2, or 3):"""
        
        response = self._call_ollama(prompt)
        if response:
            match = re.search(r'\b([0-3])\b', response)
            if match:
                return int(match.group(1))
        
        # Fallback scoring
        answer_lower = answer.lower()
        if any(word in answer_lower for word in ['no', 'nahi', 'never', 'not', 'bilkul nahi']):
            return 0
        elif any(word in answer_lower for word in ['yes', 'haan', 'always', 'roz', 'har din']):
            return 3
        elif any(word in answer_lower for word in ['sometimes', 'kabhi kabhi', 'aadhe din']):
            return 1
        else:
            return 2
    
    def get_assessment_question(self) -> str:
        """Get the current PHQ-9 question"""
        if self.current_question >= len(self.phq9_questions[self.language]):
            return None
        
        question = self.phq9_questions[self.language][self.current_question]
        
        if self.language == 'hindi':
            return f"पिछले 2 हफ्तों में, क्या आपको {question.lower()}?"
        elif self.language == 'hinglish':
            return f"Pichle 2 hafton mein, kya aapko {question}?"
        else:
            return f"Over the last 2 weeks, have you had {question.lower()}?"
    
    def generate_results(self) -> dict:
        """Generate assessment results"""
        total_score = sum(self.scores)
        
        if self.language == 'hindi':
            if total_score <= 4:
                interpretation = "न्यूनतम अवसाद"
                recommendation = "आप अच्छी स्थिति में हैं। निगरानी जारी रखें।"
            elif total_score <= 9:
                interpretation = "हल्का अवसाद"
                recommendation = "स्वास्थ्य सेवा प्रदाता से बात करने पर विचार करें।"
            elif total_score <= 14:
                interpretation = "मध्यम अवसाद"
                recommendation = "पेशेवर मदद लेने की सिफारिश।"
            elif total_score <= 19:
                interpretation = "मध्यम से गंभीर अवसाद"
                recommendation = "तत्काल पेशेवर मदद की सिफारिश।"
            else:
                interpretation = "गंभीर अवसाद"
                recommendation = "तत्काल पेशेवर मदद की आवश्यकता।"
        elif self.language == 'hinglish':
            if total_score <= 4:
                interpretation = "Minimal depression"
                recommendation = "Aap acchi condition mein hain. Monitoring continue karein."
            elif total_score <= 9:
                interpretation = "Mild depression"
                recommendation = "Healthcare provider se baat karne par vichar karein."
            elif total_score <= 14:
                interpretation = "Moderate depression"
                recommendation = "Professional help lene ki recommendation."
            elif total_score <= 19:
                interpretation = "Moderately severe depression"
                recommendation = "Immediate professional help ki recommendation."
            else:
                interpretation = "Severe depression"
                recommendation = "Urgent professional help ki zarurat hai."
        else:
            if total_score <= 4:
                interpretation = "Minimal depression"
                recommendation = "You're doing well. Continue monitoring."
            elif total_score <= 9:
                interpretation = "Mild depression"
                recommendation = "Consider talking to a healthcare provider."
            elif total_score <= 14:
                interpretation = "Moderate depression"
                recommendation = "Professional help recommended."
            elif total_score <= 19:
                interpretation = "Moderately severe depression"
                recommendation = "Immediate professional help recommended."
            else:
                interpretation = "Severe depression"
                recommendation = "Urgent professional help needed."
        
        return {
            'total_score': total_score,
            'interpretation': interpretation,
            'recommendation': recommendation
        }
    
    def process_message(self, message: str) -> str:
        """Process user message and return appropriate response"""
        
        # Add to conversation history
        self.conversation_history.append({"role": "user", "content": message})
        
        # If in assessment mode, handle assessment questions
        if self.assessment_mode:
            return self.handle_assessment_response(message)
        
        # Detect language and extract name on first message
        if not self.user_name:
            self.language = self.detect_language(message)
            self.user_name = self.extract_name(message)
        
        # Check if user seems to need help or mentions feeling down
        message_lower = message.lower()
        help_keywords = ['sad', 'depressed', 'anxious', 'worried', 'stressed', 'tired', 'hopeless', 
                        'उदास', 'चिंतित', 'थका', 'निराश', 'तनाव', 'परेशान',
                        'udaas', 'chintit', 'thaka', 'nirash', 'tension', 'pareshan']
        
        if any(keyword in message_lower for keyword in help_keywords):
            # Suggest assessment
            response = self.suggest_assessment()
            self.conversation_history.append({"role": "assistant", "content": response})
            return response
        
        # Get conversational response
        response = self.get_conversational_response(message)
        self.conversation_history.append({"role": "assistant", "content": response})
        
        return response
    
    def handle_assessment_response(self, message: str) -> str:
        """Handle responses during PHQ-9 assessment"""
        
        # Score the current question
        current_question_text = self.phq9_questions[self.language][self.current_question]
        score = self._score_with_ollama(current_question_text, message)
        self.scores.append(score)
        
        # Check for crisis (question 9 with high score)
        if self.current_question == 8 and score >= 2:
            if self.language == 'hindi':
                crisis_msg = "🚨 संकट चेतावनी: मुझे आपकी सुरक्षा की चिंता है। कृपया तुरंत किसी संकट हेल्पलाइन पर कॉल करें:\n• राष्ट्रीय आत्महत्या रोकथाम हेल्पलाइन: 988\n• आपातकालीन सेवाएं: 911\n\nआप अकेले नहीं हैं। मदद 24/7 उपलब्ध है।"
            elif self.language == 'hinglish':
                crisis_msg = "🚨 Crisis Alert: Mujhe aapki safety ki chinta hai. Please turant kisi crisis helpline par call karein:\n• National Suicide Prevention Helpline: 988\n• Emergency Services: 911\n\nAap akele nahi hain. Help 24/7 available hai."
            else:
                crisis_msg = "🚨 CRISIS ALERT: I'm concerned about your safety. Please call a crisis helpline immediately:\n• National Suicide Prevention Lifeline: 988\n• Emergency Services: 911\n\nYou are not alone. Help is available 24/7."
            
            self.conversation_history.append({"role": "assistant", "content": crisis_msg})
            return crisis_msg
        
        self.current_question += 1
        
        # Check if assessment is complete
        if self.current_question >= 9:
            results = self.generate_results()
            
            if self.language == 'hindi':
                response = f"🎉 मूल्यांकन पूरा हुआ!\n\n📋 परिणाम:\nकुल स्कोर: {results['total_score']}/27\nव्याख्या: {results['interpretation']}\nसिफारिश: {results['recommendation']}\n\nधन्यवाद {self.user_name}! आपका दिन शुभ हो।"
            elif self.language == 'hinglish':
                response = f"🎉 Assessment complete ho gaya!\n\n📋 Results:\nTotal Score: {results['total_score']}/27\nInterpretation: {results['interpretation']}\nRecommendation: {results['recommendation']}\n\nThank you {self.user_name}! Aapka din shubh ho."
            else:
                response = f"🎉 Assessment Complete!\n\n📋 Results:\nTotal Score: {results['total_score']}/27\nInterpretation: {results['interpretation']}\nRecommendation: {results['recommendation']}\n\nThank you {self.user_name}! Have a great day."
            
            # Reset for new conversation
            self.assessment_mode = False
            self.current_question = 0
            self.scores = []
            
            self.conversation_history.append({"role": "assistant", "content": response})
            return response
        
        # Get next question
        next_question = self.get_assessment_question()
        self.conversation_history.append({"role": "assistant", "content": next_question})
        return next_question
    
    def start_assessment(self) -> str:
        """Start the PHQ-9 assessment"""
        self.assessment_mode = True
        self.current_question = 0
        self.scores = []
        
        first_question = self.get_assessment_question()
        self.conversation_history.append({"role": "assistant", "content": first_question})
        return first_question

def main():
    """Main function to run the conversational PHQ-9 chatbot"""
    chatbot = ConversationalPHQ9Chatbot()
    
    print("💬 Conversational PHQ-9 Chatbot")
    print("=" * 50)
    print("Hi! I'm here to chat and help you with a mental health check if needed.")
    print("Just have a natural conversation with me!")
    print("Type 'start assessment' to begin PHQ-9 questions, or 'quit' to exit.")
    print("=" * 50)
    
    while True:
        try:
            user_input = input("\n👤 You: ").strip()
            
            if user_input.lower() in ['quit', 'exit', 'bye']:
                print("🤖 Assistant: Take care! Have a wonderful day! 👋")
                break
            
            elif user_input.lower() == 'start assessment':
                response = chatbot.start_assessment()
                print(f"🤖 Assistant: {response}")
            
            elif user_input:
                response = chatbot.process_message(user_input)
                print(f"🤖 Assistant: {response}")
            
        except KeyboardInterrupt:
            print("\n\n🤖 Assistant: Goodbye! Take care! 👋")
            break
        except Exception as e:
            print(f"🤖 Assistant: Sorry, something went wrong: {e}")

if __name__ == "__main__":
    main()
