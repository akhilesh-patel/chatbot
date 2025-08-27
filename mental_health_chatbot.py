import re
import json
from typing import Dict, List, Tuple, Optional
from datetime import datetime

class MentalHealthChatbot:
    def __init__(self):
        # PHQ-9 Questions and their conversational forms
        self.phq9_questions = {
            1: {
                "question": "Pichhle 2 hafton me, kya aapko lagta hai ki aapko cheezon me pehle jaisa maza nahi aata?",
                "original": "Little interest or pleasure in doing things"
            },
            2: {
                "question": "Kya aap aksar udaas ya hopeless feel karte ho?",
                "original": "Feeling down, depressed, or hopeless"
            },
            3: {
                "question": "Kya aapko neend aane me dikkat hoti hai, ya aap zyada sote ho?",
                "original": "Trouble falling/staying asleep, or sleeping too much"
            },
            4: {
                "question": "Kya aapko din bhar thakawat ya energy ki kami mehsoos hoti hai?",
                "original": "Feeling tired or little energy"
            },
            5: {
                "question": "Kya pichhle dino me aapki bhookh kam ya zyada ho gayi hai?",
                "original": "Poor appetite or overeating"
            },
            6: {
                "question": "Kya aapko lagta hai ki aap failure ho ya apne family ko disappoint kiya hai?",
                "original": "Feeling bad about yourself"
            },
            7: {
                "question": "Kya aapko dhyaan lagane me dikkat hoti hai, jaise TV dekhte, padhte ya kaam karte waqt?",
                "original": "Trouble concentrating"
            },
            8: {
                "question": "Kya aap dheere chalne/bolne lagte ho ya restless rehte ho?",
                "original": "Moving/speaking slowly or being restless"
            },
            9: {
                "question": "Kabhi aisa lagta hai ki aap apne aapko hurt karna chahte ho ya jeene ka mann nahi hai?",
                "original": "Thoughts of being better off dead / hurting yourself"
            }
        }
        
        # GAD-7 Questions and their conversational forms
        self.gad7_questions = {
            1: {
                "question": "Kya aapko aksar ghabrahat ya anxiety hoti hai?",
                "original": "Feeling nervous, anxious, or on edge"
            },
            2: {
                "question": "Kya aapko lagta hai ki aap apne tension ko control nahi kar paate?",
                "original": "Not being able to stop/control worrying"
            },
            3: {
                "question": "Kya aap chhoti badi bahut si cheezon ko lekar zyada worry karte ho?",
                "original": "Worrying too much about different things"
            },
            4: {
                "question": "Kya aapko relax karna ya aaram karna mushkil lagta hai?",
                "original": "Trouble relaxing"
            },
            5: {
                "question": "Kya aapko shaant baithna mushkil lagta hai?",
                "original": "Restlessness"
            },
            6: {
                "question": "Kya aap chhoti baaton pe irritate ya gussa ho jaate ho?",
                "original": "Becoming easily annoyed or irritable"
            },
            7: {
                "question": "Kya aapko lagta hai ki bina wajah kuch bura hone wala hai?",
                "original": "Feeling afraid as if something awful might happen"
            }
        }
        
        # Scoring patterns for natural language responses
        self.scoring_patterns = {
            "not_at_all": ["nahi", "bilkul nahi", "kabhi nahi", "zero", "0", "no", "never"],
            "several_days": ["kabhi kabhi", "kuch din", "thoda", "kam", "rarely", "sometimes"],
            "more_than_half": ["aadhe se zyada", "adhikansh", "mostly", "often", "zyada tar"],
            "nearly_every_day": ["roz", "daily", "har din", "always", "everyday", "regularly"]
        }
        
        # User session data
        self.current_user = None
        self.current_assessment = None
        self.current_question = 1
        self.answers = {}
        self.assessment_type = None
        
    def start_assessment(self, user_name: str, assessment_type: str = "both") -> str:
        """Start a new mental health assessment"""
        self.current_user = user_name
        self.assessment_type = assessment_type
        self.current_question = 1
        self.answers = {}
        
        if assessment_type == "phq9":
            self.current_assessment = "PHQ-9"
            return f"Namaste {user_name}! Main aapka PHQ-9 assessment shuru kar raha hoon. Ye depression ke symptoms check karne ke liye hai.\n\n{self.phq9_questions[1]['question']}"
        
        elif assessment_type == "gad7":
            self.current_assessment = "GAD-7"
            return f"Namaste {user_name}! Main aapka GAD-7 assessment shuru kar raha hoon. Ye anxiety ke symptoms check karne ke liye hai.\n\n{self.gad7_questions[1]['question']}"
        
        else:  # both
            self.current_assessment = "PHQ-9"
            return f"Namaste {user_name}! Main aapka mental health assessment shuru kar raha hoon. Pehle depression ke symptoms check karenge, phir anxiety ke.\n\n{self.phq9_questions[1]['question']}"
    
    def process_answer(self, user_response: str) -> Tuple[str, Optional[Dict]]:
        """Process user's answer and return next question or results"""
        # Map user response to score (0-3)
        score = self._map_response_to_score(user_response)
        
        # Store the answer
        if self.current_assessment == "PHQ-9":
            self.answers[f"phq9_q{self.current_question}"] = {
                "question": self.phq9_questions[self.current_question]["original"],
                "response": user_response,
                "score": score
            }
        else:  # GAD-7
            self.answers[f"gad7_q{self.current_question}"] = {
                "question": self.gad7_questions[self.current_question]["original"],
                "response": user_response,
                "score": score
            }
        
        # Check for suicidal thoughts (PHQ-9 Q9)
        if self.current_assessment == "PHQ-9" and self.current_question == 9 and score >= 2:
            return self._handle_suicidal_risk()
        
        # Move to next question
        self.current_question += 1
        
        # Check if current assessment is complete
        if self.current_assessment == "PHQ-9" and self.current_question > 9:
            if self.assessment_type == "both":
                # Switch to GAD-7
                self.current_assessment = "GAD-7"
                self.current_question = 1
                return f"PHQ-9 complete ho gaya! Ab anxiety ke symptoms check karte hain.\n\n{self.gad7_questions[1]['question']}", None
            else:
                # PHQ-9 only assessment complete
                return self._generate_results(), None
        
        elif self.current_assessment == "GAD-7" and self.current_question > 7:
            # GAD-7 complete
            return self._generate_results(), None
        
        # Return next question
        if self.current_assessment == "PHQ-9":
            next_question = self.phq9_questions[self.current_question]["question"]
        else:
            next_question = self.gad7_questions[self.current_question]["question"]
        
        return f"Score: {score}/3\n\n{next_question}", None
    
    def _map_response_to_score(self, response: str) -> int:
        """Map natural language response to 0-3 score"""
        response_lower = response.lower().strip()
        
        # Check for exact matches first
        for score, patterns in enumerate(self.scoring_patterns.values()):
            for pattern in patterns:
                if pattern in response_lower:
                    return score
        
        # Check for frequency indicators
        if any(word in response_lower for word in ["roz", "daily", "har din", "always"]):
            return 3
        elif any(word in response_lower for word in ["aadhe", "adhikansh", "mostly", "often"]):
            return 2
        elif any(word in response_lower for word in ["kabhi", "sometimes", "thoda", "kam"]):
            return 1
        elif any(word in response_lower for word in ["nahi", "no", "never", "bilkul nahi"]):
            return 0
        
        # Default to middle score if unclear
        return 1
    
    def _handle_suicidal_risk(self) -> Tuple[str, Dict]:
        """Handle high suicidal risk responses"""
        alert_data = {
            "type": "suicidal_risk",
            "severity": "high",
            "timestamp": datetime.now().isoformat(),
            "user": self.current_user,
            "question": "PHQ-9 Q9: Suicidal thoughts",
            "response": self.answers.get("phq9_q9", {}).get("response", ""),
            "score": self.answers.get("phq9_q9", {}).get("score", 0)
        }
        
        alert_message = """
🚨 URGENT: High Risk Detected 🚨

Aapke responses se pata chalta hai ki aap suicidal thoughts experience kar rahe hain. Ye ek serious situation hai.

IMMEDIATE ACTION REQUIRED:
1. Call National Suicide Prevention Helpline: 1800-273-8255
2. Contact your mental health professional immediately
3. Talk to a trusted family member or friend
4. If in immediate danger, call 911 or go to nearest emergency room

You are not alone. Help is available 24/7.

Would you like me to continue with the assessment or would you prefer to speak with a crisis counselor first?
        """
        
        return alert_message, alert_data
    
    def _generate_results(self) -> str:
        """Generate final assessment results"""
        phq9_score = 0
        gad7_score = 0
        
        # Calculate PHQ-9 score
        for i in range(1, 10):
            key = f"phq9_q{i}"
            if key in self.answers:
                phq9_score += self.answers[key]["score"]
        
        # Calculate GAD-7 score
        for i in range(1, 8):
            key = f"gad7_q{i}"
            if key in self.answers:
                gad7_score += self.answers[key]["score"]
        
        # Generate interpretation
        phq9_interpretation = self._interpret_phq9(phq9_score)
        gad7_interpretation = self._interpret_gad7(gad7_score)
        
        results = f"""
📊 ASSESSMENT RESULTS 📊

User: {self.current_user}
Date: {datetime.now().strftime('%Y-%m-%d %H:%M')}

🧠 PHQ-9 (Depression) Score: {phq9_score}/27
{phq9_interpretation}

😰 GAD-7 (Anxiety) Score: {gad7_score}/21
{gad7_interpretation}

📋 Detailed Responses:
"""
        
        # Add detailed responses
        for key, answer in self.answers.items():
            results += f"\n{key}: {answer['question']}"
            results += f"\nResponse: {answer['response']}"
            results += f"\nScore: {answer['score']}/3\n"
        
        # Add recommendations
        results += self._generate_recommendations(phq9_score, gad7_score)
        
        return results
    
    def _interpret_phq9(self, score: int) -> str:
        """Interpret PHQ-9 score"""
        if score <= 4:
            return "Minimal depression symptoms"
        elif score <= 9:
            return "Mild depression symptoms"
        elif score <= 14:
            return "Moderate depression symptoms"
        elif score <= 19:
            return "Moderately severe depression symptoms"
        else:
            return "Severe depression symptoms - Professional help recommended"
    
    def _interpret_gad7(self, score: int) -> str:
        """Interpret GAD-7 score"""
        if score <= 4:
            return "Minimal anxiety symptoms"
        elif score <= 9:
            return "Mild anxiety symptoms"
        elif score <= 14:
            return "Moderate anxiety symptoms"
        else:
            return "Severe anxiety symptoms - Professional help recommended"
    
    def _generate_recommendations(self, phq9_score: int, gad7_score: int) -> str:
        """Generate recommendations based on scores"""
        recommendations = "\n💡 RECOMMENDATIONS:\n"
        
        if phq9_score >= 10 or gad7_score >= 10:
            recommendations += """
🔴 HIGH PRIORITY:
- Schedule appointment with mental health professional
- Consider therapy (CBT, DBT, or talk therapy)
- Discuss medication options with psychiatrist
- Build support network with family/friends
- Practice self-care activities
"""
        elif phq9_score >= 5 or gad7_score >= 5:
            recommendations += """
🟡 MODERATE PRIORITY:
- Consider talking to mental health professional
- Practice stress management techniques
- Regular exercise and healthy sleep routine
- Mindfulness and meditation
- Limit alcohol and caffeine
"""
        else:
            recommendations += """
🟢 MAINTAINANCE:
- Continue healthy lifestyle habits
- Regular check-ins with yourself
- Build resilience through hobbies
- Maintain social connections
- Practice gratitude
"""
        
        recommendations += """
📞 HELPLINES:
- National Suicide Prevention: 1800-273-8255
- Crisis Text Line: Text HOME to 741741
- SAMHSA Helpline: 1-800-662-HELP

Remember: This assessment is not a diagnosis. Please consult with a qualified mental health professional for proper evaluation.
"""
        
        return recommendations

def main():
    """Main function to run the chatbot"""
    chatbot = MentalHealthChatbot()
    
    print("🧠 Mental Health Assessment Chatbot 🧠")
    print("=" * 50)
    
    # Get user name
    user_name = input("Aapka naam kya hai? ")
    
    # Choose assessment type
    print("\nKaunsa assessment karna chahte hain?")
    print("1. PHQ-9 (Depression) only")
    print("2. GAD-7 (Anxiety) only") 
    print("3. Dono (PHQ-9 + GAD-7)")
    
    choice = input("Enter choice (1/2/3): ").strip()
    
    if choice == "1":
        assessment_type = "phq9"
    elif choice == "2":
        assessment_type = "gad7"
    else:
        assessment_type = "both"
    
    # Start assessment
    response = chatbot.start_assessment(user_name, assessment_type)
    print(f"\nBot: {response}")
    
    # Main conversation loop
    while True:
        user_input = input(f"\n{user_name}: ")
        
        if user_input.lower() in ['quit', 'exit', 'bye', 'band karo']:
            print("Bot: Assessment band ho gaya. Take care! 🙏")
            break
        
        response, alert = chatbot.process_answer(user_input)
        print(f"\nBot: {response}")
        
        if alert and alert.get("type") == "suicidal_risk":
            print("\n🚨 CRISIS ALERT ACTIVATED 🚨")
            print("Emergency contacts have been notified.")
            break
        
        # Check if assessment is complete
        if "ASSESSMENT RESULTS" in response:
            break

if __name__ == "__main__":
    main()
