#!/usr/bin/env python3
"""
Demo script for Mental Health Assessment Chatbot
Shows how to use the chatbot with example conversations
"""

from mental_health_chatbot import MentalHealthChatbot
from advanced_mental_health_chatbot import AdvancedMentalHealthChatbot

def demo_basic_chatbot():
    """Demo of basic chatbot functionality"""
    print("=" * 60)
    print("🧠 BASIC MENTAL HEALTH CHATBOT DEMO 🧠")
    print("=" * 60)
    
    chatbot = MentalHealthChatbot()
    
    # Example conversation
    print("Starting PHQ-9 assessment...")
    response = chatbot.start_assessment("Demo User", "phq9")
    print(f"Bot: {response}")
    
    # Example responses for PHQ-9
    example_responses = [
        "Kabhi kabhi hota hai",
        "Roz aisa lagta hai", 
        "Haan, haftay me kuch din neend nahi aati",
        "Adhikansh din thaka hua feel karta hoon",
        "Roz lagbhag bhookh nahi lagti",
        "Nahi, aisa kabhi kabhi lagta hai",
        "Haan, lagbhag aadhe dino me",
        "Nahi, kabhi kabhi hi",
        "Haan, roz aisa sochta hoon"  # This should trigger crisis alert
    ]
    
    for i, user_response in enumerate(example_responses, 1):
        print(f"\nDemo User: {user_response}")
        response, alert = chatbot.process_answer(user_response)
        print(f"Bot: {response}")
        
        if alert and alert.get("type") == "suicidal_risk":
            print("\n🚨 CRISIS ALERT TRIGGERED! 🚨")
            break
        
        if "ASSESSMENT RESULTS" in response:
            break

def demo_advanced_chatbot():
    """Demo of advanced chatbot functionality"""
    print("\n" + "=" * 60)
    print("🧠 ADVANCED MENTAL HEALTH CHATBOT DEMO 🧠")
    print("=" * 60)
    
    chatbot = AdvancedMentalHealthChatbot()
    
    # Example conversation for both assessments
    print("Starting comprehensive assessment (PHQ-9 + GAD-7)...")
    response = chatbot.start_assessment("Advanced Demo User", "both")
    print(f"Bot: {response}")
    
    # Example responses for comprehensive assessment
    example_responses = [
        # PHQ-9 responses
        "Kabhi kabhi hota hai",
        "Nahi, aisa nahi hota",
        "Haan, raat ko neend nahi aati",
        "Thoda thakawat hoti hai",
        "Bhookh normal hai",
        "Nahi, aisa nahi lagta",
        "Kuch din focus nahi ho pata",
        "Normal hi hoon",
        "Nahi, aisa kuch nahi",  # Safe response for Q9
        
        # GAD-7 responses (after PHQ-9 completes)
        "Kabhi kabhi ghabrahat hoti hai",
        "Nahi, tension control kar leta hoon",
        "Thoda zyada worry karta hoon",
        "Relax kar leta hoon",
        "Normal hi hoon",
        "Kabhi kabhi irritate ho jata hoon",
        "Nahi, aisa kuch nahi"
    ]
    
    for i, user_response in enumerate(example_responses, 1):
        print(f"\nAdvanced Demo User: {user_response}")
        response, alert = chatbot.process_answer(user_response)
        print(f"Bot: {response}")
        
        if alert and alert.get("type") == "suicidal_risk":
            print("\n🚨 CRISIS ALERT TRIGGERED! 🚨")
            break
        
        if "COMPREHENSIVE ASSESSMENT RESULTS" in response:
            # Export results
            filename = chatbot.export_results()
            print(f"\nResults exported to: {filename}")
            break

def demo_response_mapping():
    """Demo of response mapping functionality"""
    print("\n" + "=" * 60)
    print("🧠 RESPONSE MAPPING DEMO 🧠")
    print("=" * 60)
    
    chatbot = AdvancedMentalHealthChatbot()
    
    # Test different types of responses
    test_responses = [
        ("Bilkul nahi", "Should map to 0"),
        ("Kabhi kabhi", "Should map to 1"),
        ("Aadhe din", "Should map to 2"),
        ("Roz hota hai", "Should map to 3"),
        ("Bahut zyada", "Should map to 3 (intensified)"),
        ("Thoda kam", "Should map to 1 (reduced)"),
        ("Nahi hota", "Should map to 0 (negation)"),
        ("Sometimes", "Should map to 1 (English)"),
        ("Daily", "Should map to 3 (English)"),
        ("Hamesha", "Should map to 3 (always)")
    ]
    
    print("Testing response mapping:")
    for response, expected in test_responses:
        score, confidence = chatbot._enhanced_response_mapping(response)
        print(f"'{response}' -> Score: {score}/3, Confidence: {confidence:.2f} ({expected})")

def demo_question_variations():
    """Demo of question variations"""
    print("\n" + "=" * 60)
    print("🧠 QUESTION VARIATIONS DEMO 🧠")
    print("=" * 60)
    
    chatbot = AdvancedMentalHealthChatbot()
    
    print("PHQ-9 Question Variations:")
    for i in range(1, 4):  # Show first 3 questions
        main_q = chatbot.phq9_questions[i]["question"]
        variations = chatbot.phq9_questions[i]["variations"]
        
        print(f"\nQ{i}: {main_q}")
        for j, var in enumerate(variations, 1):
            print(f"  Variation {j}: {var}")
    
    print("\nGAD-7 Question Variations:")
    for i in range(1, 4):  # Show first 3 questions
        main_q = chatbot.gad7_questions[i]["question"]
        variations = chatbot.gad7_questions[i]["variations"]
        
        print(f"\nQ{i}: {main_q}")
        for j, var in enumerate(variations, 1):
            print(f"  Variation {j}: {var}")

def main():
    """Run all demos"""
    print("🧠 MENTAL HEALTH CHATBOT DEMONSTRATION 🧠")
    print("This demo shows the capabilities of both basic and advanced chatbots")
    
    try:
        # Run demos
        demo_basic_chatbot()
        demo_advanced_chatbot()
        demo_response_mapping()
        demo_question_variations()
        
        print("\n" + "=" * 60)
        print("✅ ALL DEMOS COMPLETED SUCCESSFULLY! ✅")
        print("=" * 60)
        
        print("\n📋 KEY FEATURES DEMONSTRATED:")
        print("✅ Natural language processing")
        print("✅ Question variations for conversational flow")
        print("✅ Response mapping with confidence scoring")
        print("✅ Crisis detection and alerting")
        print("✅ Comprehensive result generation")
        print("✅ Result export functionality")
        print("✅ Risk level assessment")
        print("✅ Personalized recommendations")
        
        print("\n🚀 To run the actual chatbot:")
        print("python mental_health_chatbot.py")
        print("python advanced_mental_health_chatbot.py")
        
    except Exception as e:
        print(f"\n❌ Demo failed with error: {e}")
        print("Make sure both chatbot files are in the same directory")

if __name__ == "__main__":
    main()
