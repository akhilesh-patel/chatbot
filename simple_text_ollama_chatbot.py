#!/usr/bin/env python3
"""
Simple Text-based PHQ-9 Chatbot with Ollama Integration
A conversational mental health assessment tool
"""

import json
import requests
import re
from typing import Tuple, Optional, Dict

class SimpleTextOllamaChatbot:
    def __init__(self):
        self.name = ""
        self.current_question = 0
        self.scores = []
        self.ollama_url = "http://localhost:11434/api/generate"
        
        # PHQ-9 Questions (English only)
        self.phq9_questions = [
            "Little interest or pleasure in doing things",
            "Feeling down, depressed, or hopeless", 
            "Trouble falling/staying asleep, or sleeping too much",
            "Feeling tired or having little energy",
            "Poor appetite or overeating",
            "Feeling bad about yourself",
            "Trouble concentrating on things",
            "Moving or speaking slowly/being restless",
            "Thoughts of being better off dead or hurting yourself"
        ]
        
        # Simple scoring patterns for fallback
        self.scoring_patterns = {
            0: [r'\b(no|nahi|never|not at all|bilkul nahi|zero|0)\b', r'\b(not|nope|nah)\b'],
            1: [r'\b(sometimes|kabhi kabhi|several days|1|one)\b', r'\b(rarely|occasionally)\b'],
            2: [r'\b(often|aksar|more than half|2|two)\b', r'\b(usually|mostly)\b'],
            3: [r'\b(always|roz|every day|3|three)\b', r'\b(nearly every|almost every)\b']
        }

    def print_bot(self, message: str):
        """Print bot message with formatting"""
        print(f"🤖 Bot: {message}")

    def get_user_input(self, prompt: str = "") -> str:
        """Get user input with optional prompt"""
        if prompt:
            print(f"👤 {prompt}")
        return input("👤 You: ").strip()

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

    def _score_with_ollama(self, question: str, answer: str) -> Optional[int]:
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
            # Extract number from response
            match = re.search(r'\b([0-3])\b', response)
            if match:
                return int(match.group(1))
        return None

    def _fallback_score(self, answer: str) -> int:
        """Fallback scoring using pattern matching"""
        answer_lower = answer.lower()
        
        for score, patterns in self.scoring_patterns.items():
            for pattern in patterns:
                if re.search(pattern, answer_lower):
                    return score
        
        # Default to 1 if no pattern matches
        return 1

    def get_name(self):
        """Get user's name"""
        self.print_bot("Hello! I'm your mental health assessment chatbot.")
        self.print_bot("What's your name?")
        
        name = self.get_user_input()
        if name:
            # Extract name using simple patterns
            name_match = re.search(r'\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\b', name)
            if name_match:
                self.name = name_match.group(1)
            else:
                self.name = name.strip()
        else:
            self.name = "User"
        
        self.print_bot(f"Nice to meet you, {self.name}! Let's start your PHQ-9 assessment.")

    def ask_question(self, question_num: int) -> int:
        """Ask a single PHQ-9 question and return score"""
        question = self.phq9_questions[question_num]
        
        # Friendly question phrasing
        friendly_question = f"Over the last 2 weeks, {question.lower()}?"
        self.print_bot(friendly_question)
        
        answer = self.get_user_input()
        
        # Try Ollama scoring first
        score = self._score_with_ollama(question, answer)
        
        if score is None:
            # Fallback to pattern matching
            score = self._fallback_score(answer)
            self.print_bot(f"📊 Score: {score}/3 (pattern matching)")
        else:
            self.print_bot(f"📊 Score: {score}/3 (AI analysis)")
        
        return score

    def handle_crisis(self):
        """Handle crisis situation for suicidal thoughts"""
        self.print_bot("🚨 CRISIS ALERT: I'm concerned about your safety.")
        self.print_bot("Please call a crisis helpline immediately:")
        self.print_bot("• National Suicide Prevention Lifeline: 988")
        self.print_bot("• Crisis Text Line: Text HOME to 741741")
        self.print_bot("• Emergency Services: 911")
        self.print_bot("You are not alone. Help is available 24/7.")

    def generate_results(self) -> str:
        """Generate assessment results"""
        total_score = sum(self.scores)
        
        result = f"\n📋 PHQ-9 Assessment Results for {self.name}\n"
        result += "=" * 50 + "\n"
        
        # Individual scores
        for i, score in enumerate(self.scores, 1):
            result += f"Question {i}: {score}/3\n"
        
        result += f"\nTotal Score: {total_score}/27\n"
        
        # Interpretation
        if total_score <= 4:
            result += "Interpretation: Minimal depression\n"
            result += "Recommendation: Continue monitoring, no treatment needed"
        elif total_score <= 9:
            result += "Interpretation: Mild depression\n"
            result += "Recommendation: Consider talking to a healthcare provider"
        elif total_score <= 14:
            result += "Interpretation: Moderate depression\n"
            result += "Recommendation: Seek professional help"
        elif total_score <= 19:
            result += "Interpretation: Moderately severe depression\n"
            result += "Recommendation: Immediate professional help recommended"
        else:
            result += "Interpretation: Severe depression\n"
            result += "Recommendation: Urgent professional help needed"
        
        return result

    def save_results(self, results: str):
        """Save results to JSON file"""
        data = {
            "name": self.name,
            "assessment": "PHQ-9",
            "scores": self.scores,
            "total_score": sum(self.scores),
            "results": results,
            "timestamp": "2024"
        }
        
        filename = f"phq9_results_{self.name.lower().replace(' ', '_')}.json"
        with open(filename, 'w') as f:
            json.dump(data, f, indent=2)
        
        self.print_bot(f"📁 Results saved to {filename}")

    def start_assessment(self):
        """Start the PHQ-9 assessment"""
        self.print_bot("Let's begin your PHQ-9 depression assessment.")
        self.print_bot("I'll ask you 9 questions about how you've been feeling.")
        self.print_bot("For each question, answer naturally - I'll understand!")
        
        for i in range(9):
            self.print_bot(f"\n--- Question {i+1}/9 ---")
            score = self.ask_question(i)
            self.scores.append(score)
            
            # Crisis check for question 9 (suicidal thoughts)
            if i == 8 and score >= 2:
                self.handle_crisis()
        
        # Generate and display results
        results = self.generate_results()
        print(f"\n{results}")
        
        # Save results
        self.save_results(results)
        
        self.print_bot("Assessment complete! Thank you for sharing with me.")

def main():
    """Main function"""
    print("🧠 Simple Text PHQ-9 Chatbot with Ollama")
    print("=" * 50)
    
    chatbot = SimpleTextOllamaChatbot()
    
    try:
        chatbot.get_name()
        chatbot.start_assessment()
    except KeyboardInterrupt:
        print("\n\n👋 Assessment interrupted. Take care!")
    except Exception as e:
        print(f"\n❌ Error: {e}")

if __name__ == "__main__":
    main()
