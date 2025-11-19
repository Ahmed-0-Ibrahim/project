let conversationId = null;
let currentLanguage = 'ar';

// Initialize conversation on page load
window.onload = function() {
    startConversation();
};

async function startConversation() {
    try {
        const response = await fetch('/api/conversation/start', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                language: currentLanguage
            })
        });
        
        const data = await response.json();
        if (data.success) {
            conversationId = data.data.conversation_id;
            // Welcome message is already in HTML
        }
    } catch (error) {
        console.error('Error starting conversation:', error);
        showError('فشل في بدء المحادثة / Failed to start conversation');
    }
}

async function sendMessage() {
    const input = document.getElementById('messageInput');
    const message = input.value.trim();
    
    if (!message) return;
    
    if (!conversationId) {
        await startConversation();
    }
    
    // Add user message to chat
    addMessageToChat(message, 'user');
    
    // Clear input
    input.value = '';
    
    // Show loading
    showLoading();
    
    try {
        const response = await fetch('/api/conversation/message', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                conversation_id: conversationId,
                message: message
            })
        });
        
        const data = await response.json();
        hideLoading();
        
        if (data.success) {
            addMessageToChat(data.data.response, 'bot');
        } else {
            showError(data.error || 'حدث خطأ / An error occurred');
        }
    } catch (error) {
        hideLoading();
        console.error('Error sending message:', error);
        showError('فشل في إرسال الرسالة / Failed to send message');
    }
}

function addMessageToChat(text, sender) {
    const messagesContainer = document.getElementById('chatMessages');
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${sender}-message`;
    
    const time = new Date().toLocaleTimeString('ar-EG', { 
        hour: '2-digit', 
        minute: '2-digit' 
    });
    
    messageDiv.innerHTML = `
        <div class="message-content">
            <div class="message-text">${escapeHtml(text)}</div>
            <div class="message-time">${time}</div>
        </div>
    `;
    
    messagesContainer.appendChild(messageDiv);
    scrollToBottom();
}

function sendQuickMessage(message) {
    document.getElementById('messageInput').value = message;
    sendMessage();
}

function handleKeyPress(event) {
    if (event.key === 'Enter') {
        sendMessage();
    }
}

function setLanguage(lang) {
    currentLanguage = lang;
    
    // Update active button
    document.querySelectorAll('.lang-btn').forEach(btn => {
        btn.classList.remove('active');
    });
    document.getElementById(`lang-${lang}`).classList.add('active');
    
    // Update UI language
    const isArabic = lang === 'ar';
    document.documentElement.lang = lang;
    document.documentElement.dir = isArabic ? 'rtl' : 'ltr';
    
    // Toggle text visibility
    document.querySelectorAll('.ar-text').forEach(el => {
        el.style.display = isArabic ? 'inline' : 'none';
    });
    document.querySelectorAll('.en-text').forEach(el => {
        el.style.display = isArabic ? 'none' : 'inline';
    });
    
    // Update welcome message
    document.getElementById('welcome-ar').style.display = isArabic ? 'inline' : 'none';
    document.getElementById('welcome-en').style.display = isArabic ? 'none' : 'inline';
    
    // Update placeholder
    const input = document.getElementById('messageInput');
    input.placeholder = isArabic ? 'اكتب رسالتك هنا...' : 'Type your message here...';
    
    // Update send button
    const sendBtn = document.getElementById('sendButton');
    sendBtn.innerHTML = isArabic ? '<span>إرسال</span>' : '<span>Send</span>';
}

function showLoading() {
    document.getElementById('loading').style.display = 'flex';
}

function hideLoading() {
    document.getElementById('loading').style.display = 'none';
}

function showError(message) {
    addMessageToChat(`❌ ${message}`, 'bot');
}

function scrollToBottom() {
    const messagesContainer = document.getElementById('chatMessages');
    messagesContainer.scrollTop = messagesContainer.scrollHeight;
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

