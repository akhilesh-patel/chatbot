#!/usr/bin/env python3
"""
Simple Ollama-Enhanced Mental Health Chatbot
Uses local llama3.1 model for better response understanding
"""

import json
import requests
import random
from datetime import datetime
from typing import Tuple, Optional, Dict

class OllamaChatbot:
    def __init__(self):
        self.ollama_url = "http://localhost:11434"
        self.model = "llama3.1"
        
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
        
        self.current_user = None
        self.current_question = 0
        self.answers = []
        self.assessment_type = None
        
    def _call_ollama(self, prompt: str) -> str:
        """Call Ollama API"""
        try:
            payload = {
                "model": self.model,
                "prompt": prompt,
                "stream": False,
                "options": {"temperature": 0.0}  # Zero temperature for consistent scoring
            }
            
            response = requests.post(f"{self.ollama_url}/api/generate", json=payload, timeout=30)
            response.raise_for_status()
            
            result = response.json()
            return result.get("response", "").strip()
            
        except Exception as e:
            print(f"Ollama error: {e}")
            return ""
    
    def _score_with_llm(self, user_response: str, question: str) -> int:
        """Use LLM to score response with better prompt"""
        prompt = f"""
You are a mental health assessment expert. Score this response from 0-3 ONLY.

Question: {question}
User Response: "{user_response}"

Scoring Rules:
- 0: Not at all (nahi, no, never, bilkul nahi, nhi)
- 1: Several days (kabhi kabhi, sometimes, occasionally, thoda)
- 2: More than half days (aadhe din, mostly, often, adhikansh)
- 3: Nearly every day (roz, daily, always, hamesha, har din)

IMPORTANT: If user says "nahi", "no", "never", "nhi" - score MUST be 0.
If user says "kabhi kabhi", "sometimes" - score MUST be 1.
If user says "aadhe din", "mostly" - score MUST be 2.
If user says "roz", "daily", "always" - score MUST be 3.

Respond with ONLY the number: 0, 1, 2, or 3
"""
        
        try:
            llm_response = self._call_ollama(prompt)
            # Extract number from response
            import re
            numbers = re.findall(r'\d+', llm_response)
            if numbers:
                score = int(numbers[0])
                return min(max(score, 0), 3)  # Ensure 0-3 range
            else:
                return self._fallback_score(user_response)
                
        except:
            return self._fallback_score(user_response)
    
    def _fallback_score(self, response: str) -> int:
        """Fallback scoring with clear rules"""
        response_lower = response.lower().strip()
        
        # Clear negation patterns
        if any(word in response_lower for word in ["nahi", "no", "never", "nhi", "bilkul nahi", "nope"]):
            return 0
        # Clear frequency patterns
        elif any(word in response_lower for word in ["kabhi kabhi", "sometimes", "occasionally", "thoda", "kam"]):
            return 1
        elif any(word in response_lower for word in ["aadhe din", "mostly", "often", "adhikansh", "zyada tar"]):
            return 2
        elif any(word in response_lower for word in ["roz", "daily", "always", "hamesha", "har din", "sab din"]):
            return 3
        # Default to middle score for unclear responses
        else:
            return 1
    
    def start_assessment(self, user_name: str, assessment_type: str = "both"):
        """Start assessment"""
        self.current_user = user_name
        self.assessment_type = assessment_type
        self.current_question = 0
        self.answers = []
        
        if assessment_type == "phq9":
            return f"Namaste {user_name}! PHQ-9 assessment shuru karte hain.\n\n{self.phq9_questions[0]}"
        elif assessment_type == "gad7":
            return f"Namaste {user_name}! GAD-7 assessment shuru karte hain.\n\n{self.gad7_questions[0]}"
        else:
            return f"Namaste {user_name}! Mental health assessment shuru karte hain.\n\n{self.phq9_questions[0]}"
    
    def process_answer(self, user_response: str) -> Tuple[str, Optional[Dict]]:
        """Process user answer"""
        # Score the response
        if self.assessment_type == "phq9" or (self.assessment_type == "both" and self.current_question < 9):
            question = self.phq9_questions[self.current_question]
            score = self._score_with_llm(user_response, question)
            self.answers.append({"question": question, "response": user_response, "score": score})
            
            # Check for suicidal thoughts
            if self.current_question == 8 and score >= 2:  # PHQ-9 Q9
                return self._handle_crisis()
            
            self.current_question += 1
            
            # Check if PHQ-9 complete
            if self.current_question >= 9:
                if self.assessment_type == "both":
                    return f"PHQ-9 complete! Ab GAD-7 shuru karte hain.\n\n{self.gad7_questions[0]}", None
                else:
                    return self._generate_results(), None
            
            return f"Score: {score}/3\n\n{self.phq9_questions[self.current_question]}", None
            
        else:  # GAD-7
            gad7_index = self.current_question - 9
            question = self.gad7_questions[gad7_index]
            score = self._score_with_llm(user_response, question)
            self.answers.append({"question": question, "response": user_response, "score": score})
            
            self.current_question += 1
            gad7_index += 1
            
            if gad7_index >= 7:  # GAD-7 complete
                return self._generate_results(), None
            
            return f"Score: {score}/3\n\n{self.gad7_questions[gad7_index]}", None
    
    def _handle_crisis(self) -> Tuple[str, Dict]:
        """Handle crisis situation"""
        alert_data = {
            "type": "suicidal_risk",
            "severity": "high",
            "timestamp": datetime.now().isoformat(),
            "user": self.current_user
        }
        
        alert_message = """
🚨 URGENT: High Risk Detected 🚨

IMMEDIATE ACTION REQUIRED:
1. Call Suicide Prevention: 1800-273-8255
2. Contact mental health professional
3. Talk to trusted family/friend
4. If immediate danger: Call 911

You are not alone. Help is available 24/7.
        """
        
        return alert_message, alert_data
    
    def _generate_results(self) -> str:
        """Generate results"""
        phq9_score = sum(answer["score"] for i, answer in enumerate(self.answers) if i < 9)
        gad7_score = sum(answer["score"] for i, answer in enumerate(self.answers) if i >= 9)
        
        results = f"""
📊 OLLAMA-ENHANCED ASSESSMENT RESULTS 📊

User: {self.current_user}
Date: {datetime.now().strftime('%Y-%m-%d %H:%M')}

🧠 PHQ-9 Score: {phq9_score}/27
😰 GAD-7 Score: {gad7_score}/21

📋 Responses:
"""
        
        for i, answer in enumerate(self.answers):
            results += f"\nQ{i+1}: {answer['question']}"
            results += f"\nResponse: {answer['response']}"
            results += f"\nScore: {answer['score']}/3\n"
        
        # Add interpretation
        if phq9_score <= 4:
            phq9_interpretation = "Minimal depression"
        elif phq9_score <= 9:
            phq9_interpretation = "Mild depression"
        elif phq9_score <= 14:
            phq9_interpretation = "Moderate depression"
        else:
            phq9_interpretation = "Severe depression"
        
        if gad7_score <= 4:
            gad7_interpretation = "Minimal anxiety"
        elif gad7_score <= 9:
            gad7_interpretation = "Mild anxiety"
        elif gad7_score <= 14:
            gad7_interpretation = "Moderate anxiety"
        else:
            gad7_interpretation = "Severe anxiety"
        
        results += f"\nInterpretation:"
        results += f"\nPHQ-9: {phq9_interpretation}"
        results += f"\nGAD-7: {gad7_interpretation}"
        
        return results

def main():
    """Main function"""
    print("🧠 Ollama Mental Health Chatbot 🧠")
    print("=" * 50)
    
    # Check Ollama
    try:
        response = requests.get("http://localhost:11434/api/tags", timeout=5)
        if response.status_code == 200:
            print("✅ Ollama server running")
        else:
            print("⚠️  Ollama server issue")
    except:
        print("❌ Ollama server not found. Start with: ollama serve")
        return
    
    chatbot = OllamaChatbot()
    
    user_name = input("Aapka naam kya hai? ")
    
    print("\nAssessment type:")
    print("1. PHQ-9 only")
    print("2. GAD-7 only") 
    print("3. Both")
    
    choice = input("Choice (1/2/3): ").strip()
    
    if choice == "1":
        assessment_type = "phq9"
    elif choice == "2":
        assessment_type = "gad7"
    else:
        assessment_type = "both"
    
    response = chatbot.start_assessment(user_name, assessment_type)
    print(f"\nBot: {response}")
    
    while True:
        user_input = input(f"\n{user_name}: ")
        
        if user_input.lower() in ['quit', 'exit', 'bye']:
            print("Bot: Take care! 🙏")
            break
        
        response, alert = chatbot.process_answer(user_input)
        print(f"\nBot: {response}")
        
        if alert and alert.get("type") == "suicidal_risk":
            print("\n🚨 CRISIS ALERT! 🚨")
            break
        
        if "ASSESSMENT RESULTS" in response:
            break

if __name__ == "__main__":
    main()
