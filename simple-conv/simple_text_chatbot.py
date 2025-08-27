#!/usr/bin/env python3
"""
Simple Text-Based Mental Health Assessment Chatbot
Reliable, fast, and easy to use
"""

import json
import time
from datetime import datetime
from typing import Tuple, Optional, Dict

class SimpleTextMentalHealthChatbot:
    def __init__(self):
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
        
        # Clear scoring patterns
        self.scoring_patterns = {
            0: ["nahi", "no", "never", "nhi", "bilkul nahi", "nope", "not at all", "0"],
            1: ["kabhi kabhi", "sometimes", "occasionally", "thoda", "kam", "rarely", "1"],
            2: ["aadhe din", "mostly", "often", "adhikansh", "zyada tar", "more than half", "2"],
            3: ["roz", "daily", "always", "hamesha", "har din", "sab din", "everyday", "3"]
        }
        
        self.current_user = None
        self.current_question = 0
        self.answers = []
        self.assessment_type = None
        
    def print_bot(self, text: str):
        """Print bot message with formatting"""
        print(f"🤖 Bot: {text}")
    
    def get_user_input(self, prompt: str = "") -> str:
        """Get user input with prompt"""
        if prompt:
            print(f"👤 {prompt}")
        return input("👤 You: ").strip().lower()
    
    def _score_response(self, response: str) -> int:
        """Score response with clear pattern matching"""
        response_lower = response.lower().strip()
        
        # Check each score level
        for score, patterns in self.scoring_patterns.items():
            for pattern in patterns:
                if pattern in response_lower:
                    return score
        
        # Default to middle score if no pattern matches
        return 1
    
    def start_assessment(self, user_name: str, assessment_type: str = "both"):
        """Start assessment"""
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
        
        self.print_bot(welcome_msg)
        
        if assessment_type == "phq9":
            return self.phq9_questions[0]
        elif assessment_type == "gad7":
            return self.gad7_questions[0]
        else:
            return self.phq9_questions[0]
    
    def process_answer(self) -> Tuple[str, Optional[Dict]]:
        """Process user answer"""
        # Get user input
        user_response = self.get_user_input()
        
        if not user_response:
            self.print_bot("Maaf kijiye, main aapka jawab samajh nahi paya. Kya aap dobara type kar sakte hain?")
            return self.process_answer()
        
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
                    self.print_bot("PHQ-9 complete! Ab anxiety ke symptoms check karte hain.")
                    return self.gad7_questions[0], None
                else:
                    return self._generate_results(), None
            
            # Provide score feedback
            score_feedback = f"Score: {score}/3"
            self.print_bot(score_feedback)
            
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
            self.print_bot(score_feedback)
            
            return self.gad7_questions[gad7_index], None
    
    def _handle_crisis(self) -> Tuple[str, Dict]:
        """Handle crisis situation"""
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
        
        self.print_bot("🚨 URGENT: High Risk Detected! Please read the following emergency information carefully.")
        return crisis_message, alert_data
    
    def _generate_results(self) -> str:
        """Generate results"""
        phq9_score = sum(answer["score"] for i, answer in enumerate(self.answers) if i < 9)
        gad7_score = sum(answer["score"] for i, answer in enumerate(self.answers) if i >= 9)
        
        # Summary
        self.print_bot(f"Assessment complete! PHQ-9: {phq9_score}/27, GAD-7: {gad7_score}/21.")
        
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
        
        self.print_bot(f"PHQ-9: {phq9_interpretation}")
        self.print_bot(f"GAD-7: {gad7_interpretation}")
        
        # Generate detailed results
        results = f"""
📊 SIMPLE TEXT-ENABLED ASSESSMENT RESULTS 📊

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
    print("🧠 Simple Text-Based Mental Health Chatbot 🧠")
    print("=" * 60)
    
    chatbot = SimpleTextMentalHealthChatbot()
    
    # Greeting
    chatbot.print_bot("Namaste! Main aapka simple text-based mental health assessment chatbot hoon.")
    
    # Get user name
    user_name = chatbot.get_user_input("Aapka naam kya hai?")
    
    if not user_name:
        user_name = "User"
    
    # Choose assessment type
    chatbot.print_bot("Kaunsa assessment karna chahte hain?")
    chatbot.print_bot("1. PHQ-9 (Depression)")
    chatbot.print_bot("2. GAD-7 (Anxiety)")
    chatbot.print_bot("3. Both (PHQ-9 + GAD-7)")
    
    choice = chatbot.get_user_input("Apna choice type karein (1/2/3):")
    
    if choice == "1":
        assessment_type = "phq9"
    elif choice == "2":
        assessment_type = "gad7"
    else:
        assessment_type = "both"
    
    # Instructions
    chatbot.print_bot("Instructions:")
    chatbot.print_bot("- Har question ke liye aap Hindi ya English me answer de sakte hain")
    chatbot.print_bot("- Score 0-3 ke beech me hoga")
    chatbot.print_bot("- 0: Bilkul nahi, 1: Kabhi kabhi, 2: Aadhe din, 3: Roz")
    
    # Start assessment
    question = chatbot.start_assessment(user_name, assessment_type)
    chatbot.print_bot(question)
    
    # Main conversation loop
    while True:
        response, alert = chatbot.process_answer()
        
        if alert and alert.get("type") == "suicidal_risk":
            print("\n🚨 CRISIS ALERT! 🚨")
            break
        
        if "ASSESSMENT RESULTS" in response:
            print(response)
            break
        
        # Ask next question
        chatbot.print_bot(response)
    
    # Final message
    chatbot.print_bot("Assessment complete! Take care!")

if __name__ == "__main__":
    main()
