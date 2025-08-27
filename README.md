# 🧠 Mental Health Assessment Chatbot

A conversational AI chatbot for conducting PHQ-9 (depression) and GAD-7 (anxiety) assessments in Hindi/English with natural language processing.

## 🌟 Features

### Core Functionality
- **PHQ-9 Assessment**: 9 questions for depression screening
- **GAD-7 Assessment**: 7 questions for anxiety screening  
- **Natural Language Processing**: Understands conversational responses
- **Intelligent Scoring**: Maps responses to 0-3 scale with confidence
- **Crisis Detection**: Automatic alerting for suicidal thoughts
- **Comprehensive Results**: Detailed analysis and recommendations

### Advanced Features
- **Question Variations**: Multiple ways to ask each question
- **Context Awareness**: Understands intensity modifiers
- **Confidence Scoring**: Measures response mapping accuracy
- **Export Functionality**: Save results as JSON
- **Risk Assessment**: Overall risk level determination
- **Personalized Recommendations**: Tailored advice based on scores

## 📋 Requirements

```bash
pip install -r requirements.txt
```

**requirements.txt:**
```
# No external dependencies required
# Uses only Python standard library
```

## 🚀 Quick Start

### Basic Chatbot
```bash
python mental_health_chatbot.py
```

### Advanced Chatbot
```bash
python advanced_mental_health_chatbot.py
```

### Run Demo
```bash
python demo_chatbot.py
```

## 💬 Example Conversation

```
🧠 Mental Health Assessment Chatbot 🧠
==================================================

Aapka naam kya hai? Rahul

Kaunsa assessment karna chahte hain?
1. PHQ-9 (Depression) only
2. GAD-7 (Anxiety) only 
3. Dono (PHQ-9 + GAD-7)
Enter choice (1/2/3): 3

Bot: Good afternoon Rahul! Main aapka mental health assessment shuru kar raha hoon. 
Pehle depression ke symptoms check karenge, phir anxiety ke.

Pichhle 2 hafton me, kya aapko lagta hai ki aapko cheezon me pehle jaisa maza nahi aata?

Rahul: Kabhi kabhi hota hai

Bot: Score: 1/3

Kya aap aksar udaas ya hopeless feel karte ho?

Rahul: Nahi, aisa nahi hota

Bot: Score: 0/3

...
```

## 📊 Response Mapping

The chatbot maps natural language responses to scores:

| Response Type | Examples | Score |
|---------------|----------|-------|
| Not at all | "nahi", "bilkul nahi", "no" | 0 |
| Several days | "kabhi kabhi", "sometimes" | 1 |
| More than half | "aadhe din", "mostly" | 2 |
| Nearly every day | "roz", "daily", "always" | 3 |

### Intensity Modifiers
- **Increase**: "bahut", "zyada", "very" → +1 score
- **Decrease**: "thoda", "kam", "little" → -1 score

## 🚨 Crisis Detection

When PHQ-9 Question 9 (suicidal thoughts) gets score ≥2:

```
🚨 URGENT: High Risk Detected 🚨

IMMEDIATE ACTION REQUIRED:
1. Call National Suicide Prevention Helpline: 1800-273-8255
2. Contact your mental health professional immediately
3. Talk to a trusted family member or friend
4. If in immediate danger, call 911
```

## 📈 Score Interpretation

### PHQ-9 (Depression) - Max Score: 27
- 0-4: Minimal symptoms
- 5-9: Mild symptoms  
- 10-14: Moderate symptoms
- 15-19: Moderately severe symptoms
- 20-27: Severe symptoms

### GAD-7 (Anxiety) - Max Score: 21
- 0-4: Minimal symptoms
- 5-9: Mild symptoms
- 10-14: Moderate symptoms  
- 15-21: Severe symptoms

## 🎯 Risk Levels

| Risk Level | PHQ-9 | GAD-7 | Action |
|------------|-------|-------|--------|
| 🔴 HIGH | ≥20 | ≥15 | Emergency intervention |
| 🟠 MODERATE-HIGH | ≥15 | ≥10 | Urgent professional help |
| 🟡 MODERATE | ≥10 | ≥7 | Professional support |
| 🟢 LOW-MODERATE | ≥5 | ≥5 | Preventive measures |
| 🟢 LOW | <5 | <5 | Maintenance |

## 📁 File Structure

```
chatbot/
├── mental_health_chatbot.py          # Basic chatbot
├── advanced_mental_health_chatbot.py # Advanced features
├── demo_chatbot.py                   # Demonstration script
├── README.md                         # This file
└── requirements.txt                  # Dependencies
```

## 🔧 Customization

### Adding New Questions
```python
self.phq9_questions[10] = {
    "question": "Your new question?",
    "variations": ["Variation 1", "Variation 2"],
    "original": "Original English question",
    "category": "question_category"
}
```

### Modifying Scoring Patterns
```python
self.scoring_patterns["new_category"] = {
    "patterns": ["pattern1", "pattern2"],
    "score": 2,
    "confidence": 0.8
}
```

### Custom Response Mapping
```python
def custom_response_mapping(self, response: str) -> Tuple[int, float]:
    # Your custom logic here
    return score, confidence
```

## 📊 Output Examples

### Basic Results
```
📊 ASSESSMENT RESULTS 📊

User: Rahul
Date: 2024-01-15 14:30

🧠 PHQ-9 (Depression) Score: 8/27
Mild depression symptoms

😰 GAD-7 (Anxiety) Score: 6/21
Mild anxiety symptoms

📋 Detailed Responses:
phq9_q1: Little interest or pleasure in doing things
Response: Kabhi kabhi hota hai
Score: 1/3
```

### Advanced Results
```
📊 COMPREHENSIVE ASSESSMENT RESULTS 📊

User: Rahul
Date: 2024-01-15 14:30:45
Assessment Type: BOTH
Risk Level: 🟡 MODERATE RISK

🧠 PHQ-9 (Depression) Assessment:
Score: 8/27 (100.0% complete)
Interpretation: Mild depression symptoms - Monitor closely

😰 GAD-7 (Anxiety) Assessment:
Score: 6/21 (100.0% complete)
Interpretation: Mild anxiety symptoms - Monitor stress levels

💡 PERSONALIZED RECOMMENDATIONS:
🟡 PROFESSIONAL SUPPORT RECOMMENDED:
- Consider talking to mental health professional
- Start stress management techniques
- Regular exercise (30 mins daily)
- Mindfulness and meditation practice
```

## 🔒 Privacy & Security

- **Local Processing**: All data processed locally
- **No External APIs**: No data sent to third parties
- **Optional Export**: Results only saved if user chooses
- **Crisis Protocols**: Immediate local alerting

## ⚠️ Important Disclaimers

1. **Not a Diagnosis**: This tool is for screening only
2. **Professional Consultation**: Always consult qualified mental health professionals
3. **Crisis Situations**: Use emergency services for immediate danger
4. **Cultural Sensitivity**: Questions adapted for Indian context

## 🤝 Contributing

1. Fork the repository
2. Create feature branch
3. Add tests for new functionality
4. Submit pull request

## 📞 Support & Resources

### Crisis Helplines
- **National Suicide Prevention**: 1800-273-8255
- **Crisis Text Line**: Text HOME to 741741
- **SAMHSA Helpline**: 1-800-662-HELP

### Mental Health Resources
- Find local mental health professionals
- Online therapy platforms
- Support groups and communities
- Educational resources

## 📄 License

This project is for educational and research purposes. Please ensure proper clinical validation before clinical use.

---

**Remember**: Mental health is important. You are not alone. Help is available 24/7. 💙
