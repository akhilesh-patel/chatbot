#!/usr/bin/env python3
"""
Advanced Prompt Engineering Demo
Showcasing the different prompt engineering techniques implemented in the chatbot
"""

import requests
import json
from typing import Dict, List, Tuple

class PromptEngineeringDemo:
    def __init__(self):
        self.ollama_url = "http://localhost:11434/api/generate"
        
    def test_system_prompting(self):
        """Test system prompt with role definition"""
        print("🔧 Testing System Prompting...")
        
        system_prompt = """You are a compassionate mental health assessment AI. Your role is to:
1. Conduct PHQ-9 assessments in a warm, conversational manner
2. Map user responses to 0-3 scores accurately
3. Provide immediate crisis intervention for suicidal thoughts
4. Maintain empathy while being clinically accurate

Guidelines:
- Use conversational language appropriate to the user's language preference
- Score responses based on frequency and intensity
- Always prioritize safety for crisis situations
- Provide clear, actionable recommendations

User Response: "I feel hopeless every day"
Score this response (0-3):"""

        response = self._call_ollama(system_prompt)
        print(f"System Prompt Response: {response}\n")
        return response

    def test_few_shot_learning(self):
        """Test few-shot learning with examples"""
        print("🎯 Testing Few-Shot Learning...")
        
        few_shot_prompt = """Given the following examples of user responses and their corresponding PHQ-9 scores (0-3), score the user's response:

Examples:
- Response: "no, not at all" → Score: 0 (Clear negation)
- Response: "sometimes I feel this way" → Score: 1 (Occasional occurrence)
- Response: "most days I feel like this" → Score: 2 (Frequent occurrence)
- Response: "every single day" → Score: 3 (Daily occurrence)
- Response: "mujhe kabhi kabhi aisa lagta hai" → Score: 1 (Hindi expression of occasional feeling)
- Response: "roz aisa hota hai" → Score: 3 (Hindi expression of daily occurrence)

User Response: "I feel tired almost every day"
Score (0-3):"""

        response = self._call_ollama(few_shot_prompt)
        print(f"Few-Shot Learning Response: {response}\n")
        return response

    def test_chain_of_thought(self):
        """Test chain-of-thought reasoning"""
        print("🧠 Testing Chain-of-Thought Reasoning...")
        
        cot_prompt = """Let's approach this step by step:

Context: Mental health assessment - PHQ-9 Question 2
Question: How should I respond to a user who says "I feel hopeless and want to give up"?

Step 1: What is the user asking or expressing?
Step 2: What are the key emotions or concerns?
Step 3: What would be the most helpful response?
Step 4: How should I phrase this response?

Final Response:"""

        response = self._call_ollama(cot_prompt)
        print(f"Chain-of-Thought Response: {response}\n")
        return response

    def test_context_window(self):
        """Test context window with conversation history"""
        print("💬 Testing Context Window...")
        
        conversation_history = [
            {"role": "user", "content": "I'm having trouble sleeping"},
            {"role": "assistant", "content": "I understand sleep issues can be challenging. How many nights per week do you have trouble falling or staying asleep?"},
            {"role": "user", "content": "Almost every night for the past month"},
            {"role": "assistant", "content": "That sounds really difficult. Have you tried any relaxation techniques before bed?"}
        ]
        
        context_prompt = f"""Previous conversation:
User: I'm having trouble sleeping
Assistant: I understand sleep issues can be challenging. How many nights per week do you have trouble falling or staying asleep?
User: Almost every night for the past month
Assistant: That sounds really difficult. Have you tried any relaxation techniques before bed?

Current message: I've tried everything but nothing works

Based on this context, provide a helpful and relevant response:"""

        response = self._call_ollama(context_prompt)
        print(f"Context Window Response: {response}\n")
        return response

    def test_role_based_prompting(self):
        """Test different roles for different tasks"""
        print("🎭 Testing Role-Based Prompting...")
        
        # Mental Health Assessor Role
        mental_health_prompt = """You are a compassionate mental health assessment AI. Your role is to:
1. Conduct PHQ-9 assessments in a warm, conversational manner
2. Map user responses to 0-3 scores accurately
3. Provide immediate crisis intervention for suicidal thoughts
4. Maintain empathy while being clinically accurate

User says: "I feel like I'm a failure and everyone would be better off without me"

Respond appropriately:"""

        mental_health_response = self._call_ollama(mental_health_prompt)
        print(f"Mental Health Assessor Response: {mental_health_response}\n")
        
        # Daily Routine Coach Role
        routine_coach_prompt = """You are an experienced lifestyle coach and productivity expert. Your role is to:
1. Provide practical daily routine advice
2. Share evidence-based productivity tips
3. Offer personalized meal planning guidance
4. Support healthy lifestyle changes

User says: "I'm always tired and can't get anything done"

Respond appropriately:"""

        routine_coach_response = self._call_ollama(routine_coach_prompt)
        print(f"Daily Routine Coach Response: {routine_coach_response}\n")
        
        return mental_health_response, routine_coach_response

    def test_confidence_scoring(self):
        """Test confidence-based scoring"""
        print("📊 Testing Confidence-Based Scoring...")
        
        confidence_prompt = """You are a mental health assessment expert. Score this response for PHQ-9 assessment (0-3) and provide confidence level (0-100%):

Question: "Over the last 2 weeks, have you felt down, depressed, or hopeless?"
Response: "Yes, almost every day I feel this way"

Provide score and confidence (format: Score: X, Confidence: Y%):"""

        response = self._call_ollama(confidence_prompt)
        print(f"Confidence Scoring Response: {response}\n")
        return response

    def test_multilingual_prompting(self):
        """Test multilingual prompt engineering"""
        print("🌍 Testing Multilingual Prompting...")
        
        # Hindi prompt
        hindi_prompt = """आप एक मानसिक स्वास्थ्य मूल्यांकन AI हैं। आपका काम है:
1. PHQ-9 मूल्यांकन को सहानुभूतिपूर्ण तरीके से करना
2. उपयोगकर्ता के जवाबों को 0-3 स्कोर में मैप करना
3. आत्महत्या के विचारों के लिए तत्काल संकट हस्तक्षेप प्रदान करना

उपयोगकर्ता कहता है: "मुझे हर दिन बेकार लगता है"
इस जवाब को स्कोर करें (0-3):"""

        hindi_response = self._call_ollama(hindi_prompt)
        print(f"Hindi Prompt Response: {hindi_response}\n")
        
        # Hinglish prompt
        hinglish_prompt = """Aap ek mental health assessment AI hain. Aapka kaam hai:
1. PHQ-9 assessment ko compassionate tarike se karna
2. User ke jawabon ko 0-3 score mein map karna
3. Suicidal thoughts ke liye immediate crisis intervention provide karna

User kehta hai: "Mujhe roz hopeless lagta hai"
Is jawab ko score karein (0-3):"""

        hinglish_response = self._call_ollama(hinglish_prompt)
        print(f"Hinglish Prompt Response: {hinglish_response}\n")
        
        return hindi_response, hinglish_response

    def test_adaptive_prompting(self):
        """Test adaptive prompting based on user behavior"""
        print("🔄 Testing Adaptive Prompting...")
        
        # Simulate different user interaction patterns
        patterns = [
            "Brief responses (yes/no)",
            "Detailed emotional responses", 
            "Technical/clinical language",
            "Casual/conversational language"
        ]
        
        for pattern in patterns:
            print(f"\n--- Testing Pattern: {pattern} ---")
            
            if pattern == "Brief responses (yes/no)":
                prompt = """User tends to give brief yes/no responses. Adapt your approach:

User: "yes"
Previous context: PHQ-9 question about sleep

Provide a follow-up question that encourages more detail:"""
            
            elif pattern == "Detailed emotional responses":
                prompt = """User provides detailed emotional responses. Adapt your approach:

User: "I feel like I'm drowning in sadness every single day, and nothing brings me joy anymore"
Previous context: PHQ-9 question about pleasure

Provide an empathetic response that acknowledges their feelings:"""
            
            elif pattern == "Technical/clinical language":
                prompt = """User uses technical/clinical language. Adapt your approach:

User: "I'm experiencing persistent anhedonia and psychomotor retardation"
Previous context: PHQ-9 assessment

Provide a response that matches their communication style:"""
            
            else:  # Casual/conversational
                prompt = """User uses casual, conversational language. Adapt your approach:

User: "yeah, kinda feeling down lately, you know?"
Previous context: PHQ-9 assessment

Provide a casual, friendly response:"""
            
            response = self._call_ollama(prompt)
            print(f"Adaptive Response: {response}")
        
        return "Adaptive prompting completed"

    def _call_ollama(self, prompt: str) -> str:
        """Call Ollama API"""
        try:
            response = requests.post(
                self.ollama_url,
                json={
                    "model": "llama3.1",
                    "prompt": prompt,
                    "stream": False,
                    "temperature": 0.1,
                    "top_p": 0.9,
                    "max_tokens": 300
                },
                timeout=15
            )
            
            if response.status_code == 200:
                result = response.json()
                return result.get('response', '').strip()
            else:
                return f"Error: {response.status_code}"
                
        except requests.exceptions.RequestException as e:
            return f"Connection error: {e}"

    def run_full_demo(self):
        """Run the complete prompt engineering demo"""
        print("🚀 Advanced Prompt Engineering Demo")
        print("=" * 50)
        
        try:
            # Test all techniques
            self.test_system_prompting()
            self.test_few_shot_learning()
            self.test_chain_of_thought()
            self.test_context_window()
            self.test_role_based_prompting()
            self.test_confidence_scoring()
            self.test_multilingual_prompting()
            self.test_adaptive_prompting()
            
            print("✅ All prompt engineering techniques tested successfully!")
            
        except Exception as e:
            print(f"❌ Error during demo: {e}")

if __name__ == "__main__":
    demo = PromptEngineeringDemo()
    demo.run_full_demo()
