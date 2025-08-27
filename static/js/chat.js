// Chat functionality for PHQ-9 Mental Health Assessment
class ChatInterface {
    constructor() {
        this.chatMessages = document.getElementById('chatMessages');
        this.chatForm = document.getElementById('chatForm');
        this.messageInput = document.getElementById('messageInput');
        this.sendButton = document.getElementById('sendButton');
        this.resetButton = document.getElementById('resetButton');
        
        this.isProcessing = false;
        
        this.initializeEventListeners();
    }
    
    initializeEventListeners() {
        // Handle form submission
        this.chatForm.addEventListener('submit', (e) => {
            e.preventDefault();
            this.sendMessage();
        });
        
        // Handle reset button
        this.resetButton.addEventListener('click', () => {
            this.resetChat();
        });
        
        // Handle Enter key
        this.messageInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                this.sendMessage();
            }
        });
        
        // Auto-focus input
        this.messageInput.focus();
    }
    
    async sendMessage() {
        const message = this.messageInput.value.trim();
        if (!message || this.isProcessing) return;
        
        console.log('Sending message:', message);
        
        // Add user message to chat
        this.addMessage(message, 'user');
        this.messageInput.value = '';
        
        // Show typing indicator
        this.showTypingIndicator();
        
        // Disable input while processing
        this.setProcessingState(true);
        
        try {
            const response = await fetch('/api/chat', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ message: message })
            });
            
            const data = await response.json();
            console.log('Received response:', data);
            
            // Remove typing indicator
            this.hideTypingIndicator();
            
            if (data.error) {
                console.error('API Error:', data.error);
                this.addMessage('Sorry, there was an error. Please try again.', 'bot');
            } else {
                // Add bot response
                this.addMessage(data.message, 'bot', data.crisis);
                
                // If assessment is complete, show results
                if (data.results) {
                    this.showResults(data.results);
                }
            }
            
        } catch (error) {
            console.error('Network Error:', error);
            this.hideTypingIndicator();
            this.addMessage('Sorry, there was a connection error. Please check your internet connection and try again.', 'bot');
        }
        
        // Re-enable input
        this.setProcessingState(false);
    }
    
    addMessage(text, sender, isCrisis = false) {
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${sender}-message`;
        
        if (isCrisis) {
            messageDiv.classList.add('crisis-message');
        }
        
        const messageContent = document.createElement('div');
        messageContent.className = 'message-content';
        
        const avatar = document.createElement('div');
        avatar.className = sender === 'bot' ? 'bot-avatar' : 'user-avatar';
        avatar.textContent = sender === 'bot' ? '🤖' : '👤';
        
        const messageText = document.createElement('div');
        messageText.className = 'message-text';
        messageText.textContent = text;
        
        messageContent.appendChild(avatar);
        messageContent.appendChild(messageText);
        messageDiv.appendChild(messageContent);
        
        this.chatMessages.appendChild(messageDiv);
        this.scrollToBottom();
    }
    
    showTypingIndicator() {
        const typingDiv = document.createElement('div');
        typingDiv.className = 'message bot-message typing-indicator-message';
        typingDiv.id = 'typingIndicator';
        
        const messageContent = document.createElement('div');
        messageContent.className = 'message-content';
        
        const avatar = document.createElement('div');
        avatar.className = 'bot-avatar';
        avatar.textContent = '🤖';
        
        const typingIndicator = document.createElement('div');
        typingIndicator.className = 'typing-indicator';
        
        for (let i = 0; i < 3; i++) {
            const dot = document.createElement('div');
            dot.className = 'typing-dot';
            typingIndicator.appendChild(dot);
        }
        
        messageContent.appendChild(avatar);
        messageContent.appendChild(typingIndicator);
        typingDiv.appendChild(messageContent);
        
        this.chatMessages.appendChild(typingDiv);
        this.scrollToBottom();
    }
    
    hideTypingIndicator() {
        const typingIndicator = document.getElementById('typingIndicator');
        if (typingIndicator) {
            typingIndicator.remove();
        }
    }
    
    showResults(results) {
        // Create a results summary
        const resultsDiv = document.createElement('div');
        resultsDiv.className = 'message bot-message results-message';
        
        const messageContent = document.createElement('div');
        messageContent.className = 'message-content';
        
        const avatar = document.createElement('div');
        avatar.className = 'bot-avatar';
        avatar.textContent = '📊';
        
        const resultsText = document.createElement('div');
        resultsText.className = 'message-text';
        resultsText.innerHTML = `
            <strong>Assessment Summary:</strong><br>
            <strong>Total Score:</strong> ${results.total_score}/27<br>
            <strong>Interpretation:</strong> ${results.interpretation}<br>
            <strong>Recommendation:</strong> ${results.recommendation}<br><br>
            <em>Results saved automatically. You can start a new assessment anytime.</em>
        `;
        
        messageContent.appendChild(avatar);
        messageContent.appendChild(resultsText);
        resultsDiv.appendChild(messageContent);
        
        this.chatMessages.appendChild(resultsDiv);
        this.scrollToBottom();
    }
    
    async resetChat() {
        try {
            await fetch('/api/reset', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                }
            });
            
            // Clear chat messages
            this.chatMessages.innerHTML = '';
            
            // Add initial bot message
            this.addMessage('Hello! I\'m your mental health assessment chatbot. How are you feeling today? I can chat in English, Hindi, or Hinglish - whatever you prefer! What\'s your name?', 'bot');
            
            // Reset input
            this.messageInput.value = '';
            this.messageInput.focus();
            
        } catch (error) {
            console.error('Error resetting chat:', error);
            this.addMessage('Error resetting chat. Please refresh the page.', 'bot');
        }
    }
    
    setProcessingState(processing) {
        this.isProcessing = processing;
        this.sendButton.disabled = processing;
        this.messageInput.disabled = processing;
        
        if (processing) {
            this.sendButton.innerHTML = '<span>Processing...</span>';
        } else {
            this.sendButton.innerHTML = '<span>Send</span><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M22 2L11 13M22 2l-7 20-4-9-9-4 20-7z"/></svg>';
        }
    }
    
    scrollToBottom() {
        this.chatMessages.scrollTop = this.chatMessages.scrollHeight;
    }
}

// Initialize chat interface when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    new ChatInterface();
});
