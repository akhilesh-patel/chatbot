import requests
import json
import re
from datetime import datetime

class DailyRoutineChatbot:
    def __init__(self):
        self.ollama_url = "http://localhost:11434/api/generate"
        self.conversation_history = []
        
    def _call_ollama(self, prompt: str) -> str:
        """Call Ollama API for response"""
        try:
            payload = {
                "model": "llama3.1",
                "prompt": prompt,
                "stream": False,
                "temperature": 0.7  # Slightly higher for more natural conversation
            }
            
            response = requests.post(self.ollama_url, json=payload, timeout=10)
            if response.status_code == 200:
                return response.json().get('response', '').strip()
            else:
                return "Sorry, I'm having trouble connecting right now."
        except Exception as e:
            print(f"⚠️  Ollama error: {e}")
            return "Sorry, I'm having technical difficulties."
    
    def get_response(self, user_message: str) -> str:
        """Get a conversational response about daily routines"""
        
        # Add user message to history
        self.conversation_history.append({"role": "user", "content": user_message})
        
        # Create context-aware prompt
        current_time = datetime.now().strftime("%H:%M")
        current_day = datetime.now().strftime("%A")
        
        # Build conversation context
        context = ""
        if len(self.conversation_history) > 1:
            # Include last few exchanges for context
            recent_history = self.conversation_history[-6:]  # Last 3 exchanges
            context = "\n".join([f"{msg['role']}: {msg['content']}" for msg in recent_history[:-1]])
        
        prompt = f"""You are a friendly daily routine assistant. You help people with their daily schedules, routines, and lifestyle tips. 

Current time: {current_time} on {current_day}

{context}

User: {user_message}

Assistant: Let me help you with that! I'm here to chat about daily routines, schedules, productivity tips, and lifestyle advice. What would you like to discuss?

Please respond naturally and conversationally, as if you're a helpful friend. Keep responses friendly and practical."""
        
        # Get response from Ollama
        bot_response = self._call_ollama(prompt)
        
        # Add bot response to history
        self.conversation_history.append({"role": "assistant", "content": bot_response})
        
        # Keep history manageable (last 10 exchanges)
        if len(self.conversation_history) > 20:
            self.conversation_history = self.conversation_history[-20:]
        
        return bot_response
    
    def get_morning_routine_suggestions(self) -> str:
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
    
    def get_meal_planning_advice(self) -> str:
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

def main():
    """Main function to run the daily routine chatbot"""
    chatbot = DailyRoutineChatbot()
    
    print("🌅 Daily Routine Chatbot")
    print("=" * 40)
    print("Hi! I'm your daily routine assistant. I can help you with:")
    print("• Morning routines and habits")
    print("• Productivity tips")
    print("• Meal planning advice")
    print("• General lifestyle discussions")
    print("• Schedule management")
    print("\nType 'quit' to exit, 'morning' for morning tips, 'productivity' for productivity tips, 'meals' for meal advice")
    print("=" * 40)
    
    while True:
        try:
            user_input = input("\n👤 You: ").strip()
            
            if user_input.lower() in ['quit', 'exit', 'bye']:
                print("🤖 Assistant: Thanks for chatting! Have a great day ahead! 👋")
                break
            
            elif user_input.lower() == 'morning':
                print("🤖 Assistant: Here are some morning routine suggestions:")
                print(chatbot.get_morning_routine_suggestions())
            
            elif user_input.lower() == 'productivity':
                print("🤖 Assistant: Here are some productivity tips:")
                print(chatbot.get_productivity_tips())
            
            elif user_input.lower() == 'meals':
                print("🤖 Assistant: Here's some meal planning advice:")
                print(chatbot.get_meal_planning_advice())
            
            elif user_input:
                response = chatbot.get_response(user_input)
                print(f"🤖 Assistant: {response}")
            
        except KeyboardInterrupt:
            print("\n\n🤖 Assistant: Goodbye! Take care! 👋")
            break
        except Exception as e:
            print(f"🤖 Assistant: Sorry, something went wrong: {e}")

if __name__ == "__main__":
    main()
