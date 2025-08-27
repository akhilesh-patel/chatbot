#!/usr/bin/env python3
"""
Final Voice-Enabled Mental Health Assessment Chatbot
Better Hinglish and English support with improved speech recognition
"""

import speech_recognition as sr
import pyttsx3
import json
import time
import re
from datetime import datetime
from typing import Tuple, Optional, Dict

class FinalVoiceMentalHealthChatbot:
    def __init__(self):
        # Initialize speech recognition with error handling
        self.recognizer = sr.Recognizer()
        self.microphone = None
        self.speaker = None
        
        # Try to initialize microphone
        try:
            self.microphone = sr.Microphone()
            print("✅ Microphone initialized successfully")
        except Exception as e:
            print(f"⚠️ Microphone not available: {e}")
            print("📝 Will use text input only")
        
        # Try to initialize text-to-speech
        try:
            self.speaker = pyttsx3.init()
            voices = self.speaker.getProperty('voices')
            # Try to set Hindi voice if available
            for voice in voices:
                if 'hindi' in voice.name.lower() or 'indian' in voice.name.lower():
                    self.speaker.setProperty('voice', voice.id)
                    break
            
            self.speaker.setProperty('rate', 150)
            self.speaker.setProperty('volume', 0.9)
            print("✅ Text-to-speech initialized successfully")
        except Exception as e:
            print(f"⚠️ Text-to-speech not available: {e}")
            print("📝 Will use text output only")
        
        # PHQ-9 Questions
        self.phq9_questions = [
            "Pichhle 2 hafton me, kya aapko lagta hai ki aapko cheezon me pehle jaisa maza nahi aata?",
            "Kya aap aksar udaas ya hopeless feel karte ho?",
            "Kya aapko neend aane me dikkat hoti hai, ya aap zyada sote ho?",
            "Kya aapko din bhar thakawat ya energy ki kami mehsoos hoti hai?",
            "Kya pichhle dino me aapki bhookh kam ya zyada ho gayi hai?",
            "Kya aapko lagta hai ki aap failure ho ya apne family ko disappoint kiya hai?",
            "Kya aapko dhyaan lagane me dikkat hoti hai, jaise TV dekhte, padhte ya kaam karte waqt?",
            "Kya aap dheere chalne/bolne lagte ho ya restless rehte ho?",
            "Kabhi aisa lagta hai ki aap apne aapko hurt karna chahte ho ya jeene ka mann nahi hai?"
        ]
        
        # GAD-7 Questions
        self.gad7_questions = [
            "Kya aapko aksar ghabrahat ya anxiety hoti hai?",
            "Kya aapko lagta hai ki aap apne tension ko control nahi kar paate?",
            "Kya aap chhoti badi bahut si cheezon ko lekar zyada worry karte ho?",
            "Kya aapko relax karna ya aaram karna mushkil lagta hai?",
            "Kya aapko shaant baithna mushkil lagta hai?",
            "Kya aap chhoti baaton pe irritate ya gussa ho jaate ho?",
            "Kya aapko lagta hai ki bina wajah kuch bura hone wala hai?"
        ]
        
        # Enhanced scoring patterns for Hinglish
        self.scoring_patterns = {
            0: ["nahi", "no", "never", "nhi", "bilkul nahi", "nope", "not at all", "0", "zero", "na", "nhi hai", "no way"],
            1: ["kabhi kabhi", "sometimes", "occasionally", "thoda", "kam", "rarely", "1", "one", "kabhi", "thoda sa", "a little"],
            2: ["aadhe din", "mostly", "often", "adhikansh", "zyada tar", "more than half", "2", "two", "aadhe", "mostly", "often"],
            3: ["roz", "daily", "always", "hamesha", "har din", "sab din", "everyday", "3", "three", "always", "every day", "daily"]
        }
        
        self.current_user = None
        self.current_question = 0
        self.answers = []
        self.assessment_type = None
        
    def speak(self, text: str):
        """Convert text to speech"""
        print(f"🤖 Bot: {text}")
        if self.speaker:
            try:
                self.speaker.say(text)
                self.speaker.runAndWait()
            except Exception as e:
                print(f"⚠️ Speech error: {e}")
    
    def extract_name(self, text: str) -> str:
        """Extract name from mixed Hindi-English text"""
        text_lower = text.lower()
        
        # Enhanced patterns for name extraction
        name_patterns = [
            r'मेरा नाम (?:है |is )?([a-zA-Z\s]+)',
            r'माय नेम (?:है |is )?([a-zA-Z\s]+)',
            r'नाम (?:है |is )?([a-zA-Z\s]+)',
            r'my name (?:है |is )?([a-zA-Z\s]+)',
            r'name (?:है |is )?([a-zA-Z\s]+)',
            r'i am ([a-zA-Z\s]+)',
            r'मैं ([a-zA-Z\s]+) हूं',
            r'([a-zA-Z]{2,}\s+[a-zA-Z]{2,})',  # Two or more words with letters
            r'([a-zA-Z]{3,})',  # Single word with 3+ letters
        ]
        
        for pattern in name_patterns:
            match = re.search(pattern, text_lower)
            if match:
                name = match.group(1).strip()
                if len(name) > 2:  # Valid name length
                    return name.title()
        
        # If no pattern matches, try to extract any word that looks like a name
        words = text.split()
        for word in words:
            if len(word) > 2 and word.isalpha():
                return word.title()
        
        return "User"
    
    def listen(self) -> str:
        """Listen for user speech and convert to text"""
        if not self.microphone:
            print("🎤 Microphone not available. Please type your response:")
            return input("👤 You: ").lower()
        
        try:
            with self.microphone as source:
                print("🎤 Listening... (Speak now - you have 25 seconds)")
                self.recognizer.adjust_for_ambient_noise(source, duration=1.0)
                audio = self.recognizer.listen(source, timeout=25, phrase_time_limit=20)
            
            print("🔄 Processing speech...")
            
            # Try multiple languages for better recognition
            languages_to_try = [
                ('hi-IN', 'Hindi'),
                ('en-IN', 'Indian English'),
                ('en-US', 'US English'),
                ('en-GB', 'British English')
            ]
            
            for lang_code, lang_name in languages_to_try:
                try:
                    text = self.recognizer.recognize_google(audio, language=lang_code)
                    print(f"👤 You: {text} (Detected: {lang_name})")
                    return text.lower()
                except sr.UnknownValueError:
                    continue
                except sr.RequestError as e:
                    print(f"❌ Speech recognition error: {e}")
                    continue
            
            # If all languages fail, fallback to text input
            print("❓ Could not understand audio in any language")
            print("📝 Please type your response:")
            return input("👤 You: ").lower()
            
        except sr.WaitTimeoutError:
            print("⏰ No speech detected within 25 seconds")
            print("📝 Please type your response:")
            return input("👤 You: ").lower()
        except Exception as e:
            print(f"❌ Unexpected error: {e}")
            print("📝 Please type your response:")
            return input("👤 You: ").lower()
    
    def _score_response(self, response: str) -> int:
        """Score response with enhanced pattern matching for Hinglish"""
        response_lower = response.lower().strip()
        
        # Check each score level
        for score, patterns in self.scoring_patterns.items():
            for pattern in patterns:
                if pattern in response_lower:
                    return score
        
        # Default to middle score if no pattern matches
        return 1
    
    def start_assessment(self, user_name: str, assessment_type: str = "both"):
        """Start voice assessment"""
        self.current_user = user_name
        self.assessment_type = assessment_type
        self.current_question = 0
        self.answers = []
        
        if assessment_type == "phq9":
            welcome_msg = f"Namaste {user_name}! PHQ-9 assessment shuru karte hain."
        elif assessment_type == "gad7":
            welcome_msg = f"Namaste {user_name}! GAD-7 assessment shuru karte hain."
        else:
            welcome_msg = f"Namaste {user_name}! Mental health assessment shuru karte hain."
        
        self.speak(welcome_msg)
        
        if assessment_type == "phq9":
            return self.phq9_questions[0]
        elif assessment_type == "gad7":
            return self.gad7_questions[0]
        else:
            return self.phq9_questions[0]
    
    def process_voice_answer(self) -> Tuple[str, Optional[Dict]]:
        """Process voice answer from user"""
        # Get voice input
        user_response = self.listen()
        
        if not user_response:
            self.speak("Maaf kijiye, main aapki baat samajh nahi paya. Kya aap dobara bol sakte hain?")
            return self.process_voice_answer()
        
        # Score the response
        if self.assessment_type == "phq9" or (self.assessment_type == "both" and self.current_question < 9):
            question = self.phq9_questions[self.current_question]
            score = self._score_response(user_response)
            self.answers.append({"question": question, "response": user_response, "score": score})
            
            # Check for suicidal thoughts
            if self.current_question == 8 and score >= 2:  # PHQ-9 Q9
                return self._handle_crisis()
            
            self.current_question += 1
            
            # Check if PHQ-9 complete
            if self.current_question >= 9:
                if self.assessment_type == "both":
                    self.speak("PHQ-9 complete! Ab anxiety ke symptoms check karte hain.")
                    return self.gad7_questions[0], None
                else:
                    return self._generate_results(), None
            
            # Provide score feedback
            score_feedback = f"Score: {score}/3"
            self.speak(score_feedback)
            
            return self.phq9_questions[self.current_question], None
            
        else:  # GAD-7
            gad7_index = self.current_question - 9
            question = self.gad7_questions[gad7_index]
            score = self._score_response(user_response)
            self.answers.append({"question": question, "response": user_response, "score": score})
            
            self.current_question += 1
            gad7_index += 1
            
            if gad7_index >= 7:  # GAD-7 complete
                return self._generate_results(), None
            
            # Provide score feedback
            score_feedback = f"Score: {score}/3"
            self.speak(score_feedback)
            
            return self.gad7_questions[gad7_index], None
    
    def _handle_crisis(self) -> Tuple[str, Dict]:
        """Handle crisis situation with voice"""
        alert_data = {
            "type": "suicidal_risk",
            "severity": "high",
            "timestamp": datetime.now().isoformat(),
            "user": self.current_user
        }
        
        crisis_message = """
🚨 URGENT: High Risk Detected 🚨

Aapke responses se pata chalta hai ki aap suicidal thoughts experience kar rahe hain. 
Ye ek serious situation hai.

IMMEDIATE ACTION REQUIRED:
1. Call Suicide Prevention: 1800-273-8255
2. Contact mental health professional
3. Talk to trusted family/friend
4. If immediate danger: Call 911

You are not alone. Help is available 24/7.
        """
        
        self.speak("🚨 URGENT: High Risk Detected! Please listen carefully to the following emergency information.")
        return crisis_message, alert_data
    
    def _generate_results(self) -> str:
        """Generate results with voice feedback"""
        phq9_score = sum(answer["score"] for i, answer in enumerate(self.answers) if i < 9)
        gad7_score = sum(answer["score"] for i, answer in enumerate(self.answers) if i >= 9)
        
        # Voice summary
        self.speak(f"Assessment complete! PHQ-9: {phq9_score}/27, GAD-7: {gad7_score}/21.")
        
        # Interpretation
        if phq9_score <= 4:
            phq9_interpretation = "Minimal depression symptoms"
        elif phq9_score <= 9:
            phq9_interpretation = "Mild depression symptoms"
        elif phq9_score <= 14:
            phq9_interpretation = "Moderate depression symptoms"
        elif phq9_score <= 19:
            phq9_interpretation = "Moderately severe depression symptoms"
        else:
            phq9_interpretation = "Severe depression symptoms"
        
        if gad7_score <= 4:
            gad7_interpretation = "Minimal anxiety symptoms"
        elif gad7_score <= 9:
            gad7_interpretation = "Mild anxiety symptoms"
        elif gad7_score <= 14:
            gad7_interpretation = "Moderate anxiety symptoms"
        else:
            gad7_interpretation = "Severe anxiety symptoms"
        
        self.speak(f"PHQ-9: {phq9_interpretation}")
        self.speak(f"GAD-7: {gad7_interpretation}")
        
        # Generate detailed results
        results = f"""
📊 FINAL VOICE-ENABLED ASSESSMENT RESULTS 📊

User: {self.current_user}
Date: {datetime.now().strftime('%Y-%m-%d %H:%M')}

🧠 PHQ-9 Score: {phq9_score}/27
😰 GAD-7 Score: {gad7_score}/21

📋 Detailed Responses:
"""
        
        for i, answer in enumerate(self.answers):
            results += f"\nQ{i+1}: {answer['question']}"
            results += f"\nResponse: {answer['response']}"
            results += f"\nScore: {answer['score']}/3\n"
        
        results += f"\nInterpretation:"
        results += f"\nPHQ-9: {phq9_interpretation}"
        results += f"\nGAD-7: {gad7_interpretation}"
        
        # Add recommendations
        results += self._generate_recommendations(phq9_score, gad7_score)
        
        return results
    
    def _generate_recommendations(self, phq9_score: int, gad7_score: int) -> str:
        """Generate recommendations"""
        recommendations = "\n\n💡 RECOMMENDATIONS:\n"
        
        if phq9_score >= 15 or gad7_score >= 15:
            recommendations += """
🔴 HIGH PRIORITY:
- Schedule appointment with mental health professional immediately
- Consider therapy (CBT, DBT, or talk therapy)
- Discuss medication options with psychiatrist
- Build strong support network
- Remove access to harmful items if needed
"""
        elif phq9_score >= 10 or gad7_score >= 10:
            recommendations += """
🟠 MODERATE PRIORITY:
- Consider talking to mental health professional
- Start stress management techniques
- Regular exercise and healthy sleep routine
- Mindfulness and meditation practice
- Limit alcohol and caffeine
"""
        elif phq9_score >= 5 or gad7_score >= 5:
            recommendations += """
🟡 LOW PRIORITY:
- Monitor your mood and anxiety levels
- Practice self-care activities
- Maintain healthy lifestyle habits
- Consider talking to a counselor
- Build resilience through hobbies
"""
        else:
            recommendations += """
🟢 MAINTENANCE:
- Continue healthy habits
- Regular self-check-ins
- Build emotional resilience
- Maintain social connections
- Practice gratitude daily
"""
        
        recommendations += """
📞 HELPLINES:
- National Suicide Prevention: 1800-273-8255
- Crisis Text Line: Text HOME to 741741
- Emergency: 911

⚠️ DISCLAIMER: This assessment is not a diagnosis. Please consult with a qualified mental health professional.
"""
        
        return recommendations

def main():
    """Main function"""
    print("🎤 Final Voice-Enabled Mental Health Chatbot 🎤")
    print("=" * 65)
    
    # Check if required packages are installed
    try:
        import speech_recognition
        import pyttsx3
    except ImportError:
        print("❌ Required packages not installed.")
        print("Install with: pip install SpeechRecognition pyttsx3 pyaudio")
        return
    
    chatbot = FinalVoiceMentalHealthChatbot()
    
    # Voice greeting
    chatbot.speak("Namaste! Main aapka final voice-enabled mental health assessment chatbot hoon.")
    chatbot.speak("Aap Hinglish ya English dono me baat kar sakte hain.")
    
    # Get user name via voice
    chatbot.speak("Aapka naam kya hai? Aapko 25 seconds hain bolne ke liye.")
    
    name_response = chatbot.listen()
    user_name = chatbot.extract_name(name_response)
    
    print(f"✅ Extracted name: {user_name}")
    
    if not user_name or user_name == "User":
        chatbot.speak("Maaf kijiye, main aapka naam samajh nahi paya. Kya aap text me type kar sakte hain?")
        user_name = input("👤 Please type your name: ").strip()
        if not user_name:
            user_name = "User"
    
    # Choose assessment type via voice
    chatbot.speak("Kaunsa assessment? Ek (PHQ-9), do (GAD-7), ya teen (both)?")
    
    choice_response = chatbot.listen()
    
    if "ek" in choice_response or "1" in choice_response or "one" in choice_response:
        assessment_type = "phq9"
    elif "do" in choice_response or "2" in choice_response or "two" in choice_response:
        assessment_type = "gad7"
    else:
        assessment_type = "both"
    
    # Instructions
    chatbot.speak("Instructions:")
    chatbot.speak("Har question ke liye aap Hinglish ya English me answer de sakte hain")
    chatbot.speak("Score 0-3 ke beech me hoga")
    chatbot.speak("0: Bilkul nahi, 1: Kabhi kabhi, 2: Aadhe din, 3: Roz")
    
    # Start assessment
    question = chatbot.start_assessment(user_name, assessment_type)
    chatbot.speak(question)
    
    # Main conversation loop
    while True:
        response, alert = chatbot.process_voice_answer()
        
        if alert and alert.get("type") == "suicidal_risk":
            print("\n🚨 CRISIS ALERT! 🚨")
            break
        
        if "ASSESSMENT RESULTS" in response:
            print(response)
            break
        
        # Ask next question
        chatbot.speak(response)
    
    # Final message
    chatbot.speak("Assessment complete! Take care!")

if __name__ == "__main__":
    main()
