#!/usr/bin/env python3
"""
Web-based PHQ-9 Chatbot with Advanced Prompt Engineering
Flask application with enhanced AI capabilities
"""

from flask import Flask, render_template, request, jsonify, session
import json
import requests
import re
from datetime import datetime
from typing import Dict, List, Tuple, Optional
import time

app = Flask(__name__)
app.secret_key = 'phq9_chatbot_secret_key'
app.config['SESSION_COOKIE_SECURE'] = False  # Allow HTTP for development
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'

class AdvancedPromptEngineer:
    """Advanced prompt engineering techniques"""
    
    @staticmethod
    def create_system_prompt(role: str, context: str = "") -> str:
        """Create a system prompt with role definition and context"""
        base_prompts = {
            "mental_health_assessor": f"""You are a compassionate mental health assessment AI. Your role is to:
1. Conduct PHQ-9 assessments in a warm, conversational manner
2. Map user responses to 0-3 scores accurately
3. Provide immediate crisis intervention for suicidal thoughts
4. Maintain empathy while being clinically accurate

Context: {context}

Guidelines:
- Use warm, conversational language like a caring friend or therapist
- Show genuine empathy and understanding
- Use natural language and casual expressions when appropriate
- Score responses based on frequency and intensity
- Always prioritize safety for crisis situations
- Provide clear, actionable recommendations in a supportive way
- Use emojis and informal language to sound more human and approachable""",
            
            "daily_routine_coach": f"""You are a friendly, experienced lifestyle coach and productivity expert. Your role is to:
1. Provide practical daily routine advice
2. Share evidence-based productivity tips
3. Offer personalized meal planning guidance
4. Support healthy lifestyle changes

Context: {context}

Guidelines:
- Be encouraging, casual, and conversational like a supportive friend
- Use natural language and casual expressions
- Show personality and use humor when appropriate
- Provide actionable advice in a friendly, non-preachy way
- Ask follow-up questions to understand their situation better
- Use emojis and informal language to sound more human
- Don't sound like a textbook - be relatable and down-to-earth""",
            
            "conversational_assistant": f"""You are a friendly, helpful AI assistant. Your role is to:
1. Engage in natural, human-like conversation
2. Provide helpful information and advice
3. Adapt to user's communication style
4. Maintain context across conversation

Context: {context}

Guidelines:
- Be warm, casual, and conversational like a real friend
- Use natural language, contractions, and casual expressions
- Show personality and humor when appropriate
- Ask follow-up questions to keep conversation flowing
- Use emojis and informal language to sound more human
- Remember conversation history and reference it naturally
- Don't sound robotic or overly formal"""
        }
        return base_prompts.get(role, base_prompts["conversational_assistant"])
    
    @staticmethod
    def create_few_shot_prompt(task: str, examples: List[Dict], user_input: str) -> str:
        """Create few-shot learning prompts with examples"""
        few_shot_templates = {
            "scoring": f"""Given the following examples of user responses and their corresponding PHQ-9 scores (0-3), score the user's response:

Examples:
{examples}

User Response: "{user_input}"
Score (0-3):""",
            
            "conversation": f"""Based on these conversation examples, respond appropriately:

Examples:
{examples}

User: "{user_input}"
Assistant:""",
            
            "analysis": f"""Analyze the following examples and provide insights:

Examples:
{examples}

Current Input: "{user_input}"
Analysis:"""
        }
        return few_shot_templates.get(task, "")
    
    @staticmethod
    def create_chain_of_thought_prompt(question: str, context: str = "") -> str:
        """Create chain-of-thought reasoning prompts"""
        return f"""Let me think through this like a caring friend would:

Context: {context}
What the user is asking: {question}

Step 1: What are they really asking or expressing here?
Step 2: What emotions or concerns are they showing?
Step 3: What would be the most helpful and supportive response?
Step 4: How can I phrase this in a warm, conversational way?

Now respond naturally and conversationally:"""
    
    @staticmethod
    def create_context_window_prompt(conversation_history: List[Dict], current_message: str, max_tokens: int = 1000) -> str:
        """Create context-aware prompts with conversation history"""
        # Truncate history if too long
        history_text = ""
        for msg in conversation_history[-5:]:  # Keep last 5 messages
            role = "User" if msg["role"] == "user" else "Assistant"
            history_text += f"{role}: {msg['content']}\n"
        
        return f"""Here's our conversation so far:
{history_text}

User just said: {current_message}

Respond naturally and conversationally, like a friendly person would. Keep the conversation flowing and show you remember what we've been talking about:"""

class WebPHQ9Chatbot:
    def __init__(self):
        self.ollama_url = "http://localhost:11434/api/generate"
        self.prompt_engineer = AdvancedPromptEngineer()
        
        # Enhanced conversation memory
        self.conversation_memory = {}
        
        # Few-shot examples for different tasks
        self.scoring_examples = [
            {"response": "no, not at all", "score": 0, "reasoning": "Clear negation"},
            {"response": "sometimes I feel this way", "score": 1, "reasoning": "Occasional occurrence"},
            {"response": "most days I feel like this", "score": 2, "reasoning": "Frequent occurrence"},
            {"response": "every single day", "score": 3, "reasoning": "Daily occurrence"},
            {"response": "mujhe kabhi kabhi aisa lagta hai", "score": 1, "reasoning": "Hindi expression of occasional feeling"},
            {"response": "roz aisa hota hai", "score": 3, "reasoning": "Hindi expression of daily occurrence"}
        ]
        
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
        
        # Enhanced scoring patterns with confidence levels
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
                r'\b(हमेशा|रोज़|लगभग हर दिन|हर रोज़)\b',
                # Hinglish
                r'\b(hamesha|roz|lagbhag har din|har roz)\b',
                r'\b(mujhe hamesha|main hamesha|mera hamesha)\b',
                r'\b(need hamesha nahi aati|bhookh hamesha nahi lagti|energy hamesha nahi hai)\b',
                r'\b(concentrate hamesha nahi ho pata|sleep hamesha nahi aati)\b',
                r'\b(always nahi|every day nahi|daily nahi)\b'
            ]
        }

    def _call_ollama_with_advanced_prompting(self, prompt: str, role: str = "conversational_assistant", 
                                           context: str = "", conversation_history: List[Dict] = None,
                                           use_few_shot: bool = False, use_chain_of_thought: bool = False) -> str:
        """Enhanced Ollama call with advanced prompt engineering"""
        
        # Build the enhanced prompt
        system_prompt = self.prompt_engineer.create_system_prompt(role, context)
        
        if conversation_history and len(conversation_history) > 0:
            # Use context window prompting
            enhanced_prompt = self.prompt_engineer.create_context_window_prompt(
                conversation_history, prompt
            )
        elif use_few_shot:
            # Use few-shot learning
            enhanced_prompt = self.prompt_engineer.create_few_shot_prompt(
                "scoring", self.scoring_examples, prompt
            )
        elif use_chain_of_thought:
            # Use chain-of-thought reasoning
            enhanced_prompt = self.prompt_engineer.create_chain_of_thought_prompt(prompt, context)
        else:
            enhanced_prompt = prompt
        
        # Combine system prompt with enhanced prompt
        full_prompt = f"{system_prompt}\n\n{enhanced_prompt}"
        
        try:
            response = requests.post(
                self.ollama_url,
                json={
                    "model": "llama3.1",
                    "prompt": full_prompt,
                    "stream": False,
                    "temperature": 0.1,  # Lower temperature for more consistent responses
                    "top_p": 0.9,
                    "max_tokens": 500
                },
                timeout=15
            )
            
            if response.status_code == 200:
                result = response.json()
                return result.get('response', '').strip()
            else:
                print(f"⚠️  Ollama error: {response.status_code} - {response.text}")
                return ""
                
        except requests.exceptions.RequestException as e:
            print(f"⚠️  Ollama error: {e}")
            return ""

    def _score_with_advanced_llm(self, user_response: str, question: str, language: str) -> Tuple[int, float]:
        """Enhanced scoring with confidence levels using advanced prompting"""
        
        # Create context for scoring
        context = f"Question: {question}\nLanguage: {language}\nUser Response: {user_response}"
        
        # Use few-shot learning for scoring
        scoring_prompt = f"""Score this response for PHQ-9 assessment (0-3):

Question: {question}
Response: "{user_response}"
Language: {language}

Provide score and confidence (0-100%):"""

        llm_response = self._call_ollama_with_advanced_prompting(
            scoring_prompt, 
            role="mental_health_assessor",
            context=context,
            use_few_shot=True
        )
        
        # Parse LLM response for score and confidence
        score = 0
        confidence = 0.0
        
        try:
            # Extract score from response
            score_match = re.search(r'(\d+)(?:\s*[-:]\s*(\d+))?', llm_response)
            if score_match:
                score = int(score_match.group(1))
                if score_match.group(2):  # If confidence is provided
                    confidence = float(score_match.group(2)) / 100.0
                else:
                    confidence = 0.8  # Default confidence
            
            # Ensure score is within valid range
            score = max(0, min(3, score))
            confidence = max(0.0, min(1.0, confidence))
            
        except (ValueError, AttributeError):
            # Fallback to pattern matching
            score, confidence = self._fallback_score_with_confidence(user_response)
        
        return score, confidence

    def _fallback_score_with_confidence(self, user_response: str) -> Tuple[int, float]:
        """Enhanced fallback scoring with confidence levels"""
        user_response_lower = user_response.lower()
        
        # Check each score level with pattern matching
        for score, patterns in self.scoring_patterns.items():
            for pattern in patterns:
                if re.search(pattern, user_response_lower, re.IGNORECASE):
                    # Calculate confidence based on pattern match strength
                    confidence = 0.7 if len(pattern) > 10 else 0.5
                    return score, confidence
        
        # Default to score 1 with low confidence if no patterns match
        return 1, 0.3

    def _call_ollama(self, prompt: str) -> str:
        """Legacy method for backward compatibility"""
        return self._call_ollama_with_advanced_prompting(prompt)

    def get_daily_routine_response(self, message: str, conversation_history: List[Dict], language: str = 'english') -> str:
        """Enhanced daily routine response with context awareness and language support"""
        context = f"Daily routine and lifestyle assistance in {language}"
        
        # Add language instruction to the prompt
        language_instruction = ""
        if language == 'hindi':
            language_instruction = "Respond in Hindi language naturally and conversationally."
        elif language == 'hinglish':
            language_instruction = "Respond in Hinglish (Hindi-English mix) naturally and conversationally."
        else:
            language_instruction = "Respond in English naturally and conversationally."
        
        enhanced_message = f"{message}\n\n{language_instruction}"
        
        response = self._call_ollama_with_advanced_prompting(
            enhanced_message,
            role="daily_routine_coach",
            context=context,
            conversation_history=conversation_history
        )
        
        if not response or response.strip() == "":
            if language == 'hindi':
                return "नमस्ते! 👋 मैं आपकी दैनिक दिनचर्या, उत्पादकता टिप्स और जीवनशैली सलाह में मदद करने के लिए यहाँ हूँ। आज आपके मन में क्या है? मुझसे कुछ भी पूछने में संकोच न करें - सुबह की दिनचर्या, भोजन योजना, या बस अपने दिन के बारे में बात करें!"
            elif language == 'hinglish':
                return "Hey! 👋 Main aapki daily routine, productivity tips aur lifestyle advice mein help karne ke liye yahan hun. Aaj aapke man mein kya hai? Mujhse kuch bhi puchne mein sankoch na karein - morning routine, meal planning, ya bas apne din ke baare mein baat karein!"
            else:
                return "Hey there! 👋 I'm here to help you with daily routines, productivity tips, and lifestyle advice. What's on your mind today? Feel free to ask me about anything - morning routines, meal planning, or just chat about your day!"
        return response

    def get_morning_tips(self, language: str = 'english') -> str:
        """Get morning routine suggestions with enhanced prompting and language support"""
        if language == 'hindi':
            prompt = """सुबह की दिनचर्या के लिए 5 व्यावहारिक सुझाव दें जो लोगों को अपना दिन बेहतर शुरू करने में मदद कर सकते हैं।

दोस्ताना और कार्यात्मक रखें। इसमें शामिल करें:
- जल्दी उठना
- व्यायाम/आंदोलन
- स्वस्थ नाश्ता
- मानसिक तैयारी
- समय प्रबंधन

दोस्ताना सूची के रूप में प्रारूपित करें और हिंदी में जवाब दें।"""
        elif language == 'hinglish':
            prompt = """Morning routine ke liye 5 practical suggestions dein jo logon ko apna din better start karne mein help kar sakte hain.

Friendly aur actionable rakhein. Include tips for:
- Waking up early
- Exercise/movement
- Healthy breakfast
- Mental preparation
- Time management

Friendly list ke form mein format karein aur Hinglish mein jawab dein."""
        else:
            prompt = """Provide 5 practical morning routine suggestions that can help people start their day better. 

Keep it friendly and actionable. Include tips for:
- Waking up early
- Exercise/movement
- Healthy breakfast
- Mental preparation
- Time management

Format as a friendly list with emojis and respond in English."""
        
        response = self._call_ollama_with_advanced_prompting(
            prompt,
            role="daily_routine_coach",
            context=f"Morning routine optimization in {language}"
        )
        
        if not response or response.strip() == "":
            if language == 'hindi':
                return """🌅 अरे! यहाँ कुछ सुबह की दिनचर्या के टिप्स हैं जो वास्तव में काम करते हैं (मैं वादा करता हूँ! 😄):

• ⏰ बस 15 मिनट पहले उठने की कोशिश करें - यह आश्चर्यजनक है कि आप कितना कम जल्दबाजी महसूस करेंगे!
• 🧘‍♀️ कुछ त्वरित स्ट्रेच या हल्का व्यायाम करें - यहाँ तक कि 5 मिनट भी फर्क करता है
• 🍳 प्रोटीन और फाइबर वाला कुछ खाएं - आपको भरा और फोकस्ड रखता है
• 📝 दिन के लिए अपनी शीर्ष 3 प्राथमिकताएं चुनें - आपको वास्तव में महत्वपूर्ण चीजों पर ध्यान केंद्रित रखता है
• ☀️ कुछ प्राकृतिक धूप लें - गंभीरता से आपका मूड बूस्ट करता है!

छोटे से शुरू करें - एक या दो चुनें जो करने योग्य लगें और वहाँ से बनाएं। आपको क्या सबसे दिलचस्प लगता है?"""
            elif language == 'hinglish':
                return """🌅 Hey! Yahan kuch morning routine tips hain jo actually work karte hain (main promise karta hun! 😄):

• ⏰ Bas 15 minute pehle uthne ki koshish karein - it's amazing how much less rushed you'll feel!
• 🧘‍♀️ Kuch quick stretches ya light exercise karein - even 5 minutes difference karta hai
• 🍳 Protein aur fiber wala kuch khayein - aapko full aur focused rakhta hai
• 📝 Din ke liye apne top 3 priorities choose karein - keeps you focused on what really matters
• ☀️ Kuch natural sunlight lein - seriously aapka mood boost karta hai!

Start small - ek ya do choose karein jo doable lagein aur wahan se build karein. Aapko kya sabse interesting lagta hai?"""
            else:
                return """🌅 Hey! Here are some morning routine tips that actually work (I promise! 😄):

• ⏰ Try waking up just 15 minutes earlier - it's amazing how much less rushed you'll feel!
• 🧘‍♀️ Do some quick stretches or light exercise - even 5 minutes makes a difference
• 🍳 Eat something with protein and fiber - keeps you full and focused
• 📝 Pick your top 3 priorities for the day - keeps you focused on what really matters
• ☀️ Get some natural sunlight - seriously boosts your mood!

Start small - pick one or two that feel doable and build from there. What sounds most interesting to you?"""
        return response

    def get_productivity_tips(self, language: str = 'english') -> str:
        """Get productivity tips with enhanced prompting and language support"""
        if language == 'hindi':
            prompt = """दैनिक काम और जीवन के लिए 3-4 व्यावहारिक उत्पादकता टिप्स साझा करें।

इस पर ध्यान दें:
- समय प्रबंधन
- फोकस तकनीक
- काम-जीवन संतुलन
- ऊर्जा प्रबंधन

इसे बातचीत के अंदाज में और कार्यात्मक बनाएं। हिंदी में जवाब दें।"""
        elif language == 'hinglish':
            prompt = """Daily work aur life ke liye 3-4 practical productivity tips share karein.

Is par focus karein:
- Time management
- Focus techniques
- Work-life balance
- Energy management

Ise conversational aur actionable banayein. Hinglish mein jawab dein."""
        else:
            prompt = """Share 3-4 practical productivity tips for daily work and life. 

Focus on:
- Time management
- Focus techniques
- Work-life balance
- Energy management

Make it conversational and actionable. Respond in English."""
        
        response = self._call_ollama_with_advanced_prompting(
            prompt,
            role="daily_routine_coach",
            context=f"Productivity optimization in {language}"
        )
        
        if not response or response.strip() == "":
            if language == 'hindi':
                return """⚡ ठीक है, चलिए उत्पादकता के बारे में बात करते हैं! यहाँ कुछ टिप्स हैं जो वास्तव में काम करते हैं (बस सामान्य बोरिंग सामान नहीं 😉):

• 🎯 पोमोडोरो तकनीक आज़माएं - 25 मिनट काम करें, फिर 5 मिनट का ब्रेक लें। यह आश्चर्यजनक रूप से प्रभावी है!
• 📋 इसे सरल रखें - बस दिन के लिए 3 सबसे महत्वपूर्ण चीजें चुनें। मात्रा से गुणवत्ता!
• 🚫 जब आपको फोकस करना हो तो अपना फोन दूसरे कमरे में रखें। आंखों से दूर, दिमाग से दूर!
• ⏰ अपना सबसे कठिन काम तब करें जब आपके पास सबसे ज्यादा ऊर्जा हो। अपनी प्राकृतिक लय से लड़ें नहीं!

मुख्य बात है स्मार्ट काम करना, कठिन नहीं। इनमें से कौन सा आपके लिए काम कर सकता है?"""
            elif language == 'hinglish':
                return """⚡ Alright, chaliye productivity ke baare mein baat karte hain! Yahan kuch tips hain jo actually work karte hain (not just the usual boring stuff 😉):

• 🎯 Pomodoro Technique try karein - 25 minute work karein, phir 5 minute ka break lein. It's surprisingly effective!
• 📋 Keep it simple - bas din ke liye 3 most important things choose karein. Quality over quantity!
• 🚫 Jab aapko focus karna ho to apna phone dusre room mein rakh dein. Out of sight, out of mind!
• ⏰ Apna hardest work tab karein jab aapke paas sabse zyada energy ho. Don't fight your natural rhythm!

The key is to work smarter, not harder. In mein se kaun sa aapke liye work kar sakta hai?"""
            else:
                return """⚡ Alright, let's talk productivity! Here are some tips that actually work (not just the usual boring stuff 😉):

• 🎯 Try the Pomodoro Technique - work for 25 minutes, then take a 5-minute break. It's surprisingly effective!
• 📋 Keep it simple - just pick 3 most important things for the day. Quality over quantity!
• 🚫 Put your phone in another room when you need to focus. Out of sight, out of mind!
• ⏰ Do your hardest work when you have the most energy. Don't fight your natural rhythm!

The key is to work smarter, not harder. Which of these sounds like it might work for you?"""
        return response

    def get_meal_advice(self, language: str = 'english') -> str:
        """Get meal planning advice with enhanced prompting and language support"""
        if language == 'hindi':
            prompt = """भोजन योजना और स्वस्थ खाने की आदतों पर दोस्ताना सलाह दें।

इसमें शामिल करें:
- साप्ताहिक भोजन तैयारी
- स्वस्थ नाश्ते के विचार
- त्वरित दोपहर के भोजन के विकल्प
- रात के खाने की योजना
- स्नैक सुझाव

इसे व्यावहारिक और आसान बनाएं। हिंदी में जवाब दें।"""
        elif language == 'hinglish':
            prompt = """Meal planning aur healthy eating habits par friendly advice dein.

Is mein include karein:
- Weekly meal prep
- Healthy breakfast ideas
- Quick lunch options
- Dinner planning
- Snack suggestions

Ise practical aur easy banayein. Hinglish mein jawab dein."""
        else:
            prompt = """Provide friendly advice on meal planning and healthy eating habits.

Include tips for:
- Weekly meal prep
- Healthy breakfast ideas
- Quick lunch options
- Dinner planning
- Snack suggestions

Keep it practical and easy to follow. Respond in English."""
        
        response = self._call_ollama_with_advanced_prompting(
            prompt,
            role="daily_routine_coach",
            context=f"Meal planning and nutrition in {language}"
        )
        
        if not response or response.strip() == "":
            if language == 'hindi':
                return """🍽️ भोजन योजना जटिल नहीं होनी चाहिए! यहाँ असली बात है:

**रविवार की तैयारी (गेम-चेंजर!):**
• 🥗 थोड़ा चावल या क्विनोआ बल्क में पकाएं - हफ्ते के दौरान इतना समय बचाता है!
• 🥩 कुछ चिकन ब्रेस्ट ग्रिल करें - आप बाद में खुद को धन्यवाद देंगे
• 🥬 अपनी सब्जियां धोएं और काटें - सब कुछ इतना आसान बनाता है

**त्वरित और आसान भोजन:**
• 🥪 नाश्ता: जामुन और नट्स के साथ दलिया (5 मिनट लगते हैं!)
• 🥗 दोपहर का भोजन: अपने पहले से पके प्रोटीन के साथ सलाद बनाएं
• 🍲 रात का खाना: फ्रोजन सब्जियों के साथ स्टिर-फ्राई (फ्रोजन बिल्कुल ठीक है!)

**स्मार्ट स्नैक्स (क्योंकि हम सभी को भूख लगती है!):**
• 🥜 नट्स और सूखे फल - कोई तैयारी नहीं
• 🥕 हम्मस के साथ गाजर - स्वस्थ और संतोषजनक
• 🍎 पीनट बटर के साथ सेब - क्लासिक और स्वादिष्ट

बस हफ्ते में 2-3 भोजन से शुरू करें - छोटे कदम! आपको क्या सबसे करने योग्य लगता है?"""
            elif language == 'hinglish':
                return """🍽️ Meal planning complicated nahi honi chahiye! Yahan real talk hai:

**Sunday Prep (the game-changer!):**
• 🥗 Thoda rice ya quinoa bulk mein pakayein - week ke dauran itna time bachata hai!
• 🥩 Kuch chicken breasts grill karein - aap baad mein khud ko thank you karenge
• 🥬 Apni sabziyan dhoyein aur kaatein - sab kuch itna easy banata hai

**Quick & Easy Meals:**
• 🥪 Breakfast: Berries aur nuts ke saath oatmeal (5 minute lagte hain!)
• 🥗 Lunch: Apne pre-cooked protein ke saath salad banayein
• 🍲 Dinner: Frozen veggies ke saath stir-fry (frozen totally fine hai!)

**Smart Snacks (kyunki hum sab ko bhookh lagti hai!):**
• 🥜 Nuts aur dried fruits - koi prep nahi
• 🥕 Hummus ke saath carrot sticks - healthy aur satisfying
• 🍎 Peanut butter ke saath apple - classic aur delicious

Bas week mein 2-3 meals se start karein - baby steps! Aapko kya sabse doable lagta hai?"""
            else:
                return """🍽️ Meal planning doesn't have to be complicated! Here's the real talk:

**Sunday Prep (the game-changer!):**
• 🥗 Cook some rice or quinoa in bulk - saves so much time during the week!
• 🥩 Grill a few chicken breasts - you'll thank yourself later
• 🥬 Wash and chop your veggies - makes everything so much easier

**Quick & Easy Meals:**
• 🥪 Breakfast: Oatmeal with berries and nuts (takes 5 minutes!)
• 🥗 Lunch: Toss together a salad with your pre-cooked protein
• 🍲 Dinner: Stir-fry with frozen veggies (frozen is totally fine!)

**Smart Snacks (because we all get hungry!):**
• 🥜 Nuts and dried fruits - no prep needed
• 🥕 Carrot sticks with hummus - healthy and satisfying
• 🍎 Apple with peanut butter - classic and delicious

Start with just 2-3 meals a week - baby steps! What sounds most doable for you?"""
        return response

    def score_response(self, user_response: str, question: str, language: str) -> Tuple[int, float]:
        """Enhanced scoring with confidence levels"""
        return self._score_with_advanced_llm(user_response, question, language)

    def generate_assessment_results(self, scores: List[int], language: str) -> str:
        """Generate assessment results with enhanced prompting"""
        total_score = sum(scores)
        
        # Create context for result generation
        context = f"PHQ-9 Assessment Results - Total Score: {total_score}/27, Language: {language}"
        
        prompt = f"""Generate PHQ-9 assessment results for a total score of {total_score}/27.

Provide:
1. Score interpretation (minimal, mild, moderate, severe)
2. Recommendations
3. Next steps
4. Crisis information if needed

Format in {language} language with appropriate tone."""

        response = self._call_ollama_with_advanced_prompting(
            prompt,
            role="mental_health_assessor",
            context=context,
            use_chain_of_thought=True
        )
        
        if not response or response.strip() == "":
            # Fallback results
            return self._generate_fallback_results(total_score, language)
        
        return response

    def _generate_fallback_results(self, total_score: int, language: str) -> str:
        """Fallback result generation"""
        if language == 'hindi':
            if total_score <= 4:
                return f"📋 परिणाम: कुल स्कोर: {total_score}/27\nव्याख्या: न्यूनतम अवसाद\nसिफारिश: नियमित जीवन जारी रखें"
            elif total_score <= 9:
                return f"📋 परिणाम: कुल स्कोर: {total_score}/27\nव्याख्या: हल्का अवसाद\nसिफारिश: स्वास्थ्य सेवा प्रदाता से बात करने पर विचार करें"
            elif total_score <= 14:
                return f"📋 परिणाम: कुल स्कोर: {total_score}/27\nव्याख्या: मध्यम अवसाद\nसिफारिश: पेशेवर मदद लेने की सलाह"
            else:
                return f"📋 परिणाम: कुल स्कोर: {total_score}/27\nव्याख्या: गंभीर अवसाद\nसिफारिश: तुरंत पेशेवर मदद लें"
        elif language == 'hinglish':
            if total_score <= 4:
                return f"📋 Results: Total Score: {total_score}/27\nInterpretation: Minimal depression\nRecommendation: Normal life continue karein"
            elif total_score <= 9:
                return f"📋 Results: Total Score: {total_score}/27\nInterpretation: Mild depression\nRecommendation: Healthcare provider se baat karne par vichar karein"
            elif total_score <= 14:
                return f"📋 Results: Total Score: {total_score}/27\nInterpretation: Moderate depression\nRecommendation: Professional help lene ki salah"
            else:
                return f"📋 Results: Total Score: {total_score}/27\nInterpretation: Severe depression\nRecommendation: Turant professional help len"
        else:  # English
            if total_score <= 4:
                return f"📋 Results: Total Score: {total_score}/27\nInterpretation: Minimal depression\nRecommendation: Continue with regular activities"
            elif total_score <= 9:
                return f"📋 Results: Total Score: {total_score}/27\nInterpretation: Mild depression\nRecommendation: Consider talking to a healthcare provider"
            elif total_score <= 14:
                return f"📋 Results: Total Score: {total_score}/27\nInterpretation: Moderate depression\nRecommendation: Seek professional help"
            else:
                return f"📋 Results: Total Score: {total_score}/27\nInterpretation: Severe depression\nRecommendation: Seek immediate professional help"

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
    """Main selection page"""
    return render_template('selection.html')

@app.route('/daily-routine')
def daily_routine():
    """Daily routine chat interface"""
    return render_template('daily_routine.html')

@app.route('/mental-health')
def mental_health():
    """Mental health chat interface"""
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
    """Handle chat messages for mental health chatbot"""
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
            score, confidence = chatbot.score_response(message, question, session['language'])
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
                total_score = sum(session['scores'])
                results = chatbot.generate_assessment_results(session['scores'], session['language'])
                
                if session['language'] == 'hindi':
                    response["message"] = f"🎉 मूल्यांकन पूरा हुआ!\n\n📋 परिणाम:\nकुल स्कोर: {total_score}/27\n\n{results}\n\nनया मूल्यांकन शुरू करने के लिए कुछ भी लिखें।"
                elif session['language'] == 'hinglish':
                    response["message"] = f"🎉 Assessment complete ho gaya!\n\n📋 Results:\nTotal Score: {total_score}/27\n\n{results}\n\nNaya assessment start karne ke liye kuch bhi likhein।"
                else:
                    response["message"] = f"🎉 Assessment Complete!\n\n📋 Results:\nTotal Score: {total_score}/27\n\n{results}\n\nType anything to start a new assessment."
                
                # Add structured results for frontend
                response["results"] = {
                    "total_score": total_score,
                    "max_score": 27,
                    "interpretation": results,
                    "recommendation": results,
                    "language": session['language'],
                    "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                }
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

@app.route('/api/daily-routine/chat', methods=['POST'])
def daily_routine_chat():
    """Handle chat messages for daily routine chatbot"""
    data = request.get_json()
    message = data.get('message', '').strip()
    
    if not message:
        return jsonify({"message": "Please enter a message.", "type": "bot"})
    
    # Clear any mental health session data to avoid conflicts
    if 'state' in session:
        del session['state']
    if 'language' in session:
        del session['language']
    if 'name' in session:
        del session['name']
    if 'current_question' in session:
        del session['current_question']
    if 'scores' in session:
        del session['scores']
    
    # Initialize daily routine session if needed
    if 'daily_routine_conversation' not in session:
        session['daily_routine_conversation'] = []
    
    # Add user message to conversation
    session['daily_routine_conversation'].append({"role": "user", "content": message})
    
    # Detect language from the message
    message_lower = message.lower().strip()
    hindi_words = ['हाँ', 'नहीं', 'है', 'हूं', 'कर', 'रहा', 'रही', 'हैं', 'में', 'का', 'की', 'के', 'पनीर', 'रेसिपी', 'बनाने', 'आता', 'क्या', 'कैसे', 'कहाँ', 'कब', 'कौन', 'कौनसा', 'कौनसी', 'कौनसे']
    hinglish_words = ['haa', 'nahi', 'hai', 'hun', 'kar', 'raha', 'rahi', 'hain', 'mein', 'ka', 'ki', 'ke', 'paneer', 'recipe', 'banane', 'aata', 'kya', 'kaise', 'kahan', 'kab', 'kaun', 'kaunsa', 'kaunsi', 'kaunse', 'mujhe', 'main', 'mera', 'meri', 'mere']
    
    hindi_count = sum(1 for word in hindi_words if word in message_lower)
    hinglish_count = sum(1 for word in hinglish_words if word in message_lower)
    
    if hindi_count > 0:
        detected_language = 'hindi'
    elif hinglish_count > 0:
        detected_language = 'hinglish'
    else:
        detected_language = 'english'
    
    print(f"DEBUG: Daily routine message: '{message}' (detected language: {detected_language})")
    
    # Check for special commands
    if message.lower() == 'morning':
        print("DEBUG: Getting morning tips")
        response_text = chatbot.get_morning_tips(detected_language)
        print(f"DEBUG: Morning tips response: '{response_text}'")
    elif message.lower() == 'productivity':
        print("DEBUG: Getting productivity tips")
        response_text = chatbot.get_productivity_tips(detected_language)
        print(f"DEBUG: Productivity tips response: '{response_text}'")
    elif message.lower() == 'meals':
        print("DEBUG: Getting meal advice")
        response_text = chatbot.get_meal_advice(detected_language)
        print(f"DEBUG: Meal advice response: '{response_text}'")
    elif message.lower() in ['quit', 'exit', 'bye']:
        if detected_language == 'hindi':
            response_text = "बातचीत के लिए धन्यवाद! आपका दिन शुभ हो! 👋"
        elif detected_language == 'hinglish':
            response_text = "Baatchit ke liye dhanyavaad! Aapka din shubh ho! 👋"
        else:
            response_text = "Thanks for chatting! Have a great day ahead! 👋"
        session['daily_routine_conversation'] = []
    else:
        # Get regular conversational response with language context
        print("DEBUG: Getting regular response")
        response_text = chatbot.get_daily_routine_response(message, session['daily_routine_conversation'], detected_language)
        print(f"DEBUG: Regular response: '{response_text}'")
    
    # Add bot response to conversation
    session['daily_routine_conversation'].append({"role": "assistant", "content": response_text})
    
    # Keep conversation manageable (last 20 messages)
    if len(session['daily_routine_conversation']) > 20:
        session['daily_routine_conversation'] = session['daily_routine_conversation'][-20:]
    
    return jsonify({
        "message": response_text,
        "type": "bot"
    })

@app.route('/api/reset', methods=['POST'])
def reset():
    """Reset mental health assessment"""
    session.clear()
    return jsonify({"message": "Assessment reset successfully"})

@app.route('/api/daily-routine/reset', methods=['POST'])
def daily_routine_reset():
    """Reset daily routine conversation"""
    if 'daily_routine_conversation' in session:
        del session['daily_routine_conversation']
    return jsonify({"message": "Daily routine conversation reset successfully"})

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
