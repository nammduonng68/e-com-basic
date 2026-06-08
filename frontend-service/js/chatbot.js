// AI Chatbot Widget
class AIChatbot {
    constructor() {
        this.apiUrl = 'http://localhost:8080/ai';
        this.sessionId = 'session-' + Date.now();
        this.isOpen = false;
        this.isMinimized = false;
        this.init();
    }

    init() {
        this.createWidget();
        this.attachEvents();
        this.addWelcomeMessage();
    }

    createWidget() {
        const widgetHTML = `
            <div id="ai-chatbot-widget" class="ai-chatbot-widget">
                <!-- Toggle Button -->
                <div class="chatbot-toggle" id="chatbotToggle">
                    <span class="toggle-icon">💬</span>
                    <span class="notification-badge" id="notificationBadge" style="display: none;">1</span>
                </div>

                <!-- Chat Window -->
                <div class="chatbot-window" id="chatbotWindow" style="display: none;">
                    <!-- Header -->
                    <div class="chatbot-header">
                        <div class="header-content">
                            <div class="bot-avatar">🤖</div>
                            <div class="header-text">
                                <h3>AI Shopping Assistant</h3>
                                <p class="status">Online</p>
                            </div>
                        </div>
                        <div class="header-actions">
                            <button class="minimize-btn" id="minimizeBtn" title="Thu nhỏ">−</button>
                            <button class="close-btn" id="closeBtn" title="Đóng">×</button>
                        </div>
                    </div>

                    <!-- Messages Container -->
                    <div class="chatbot-messages" id="chatbotMessages">
                        <!-- Messages will be added here -->
                    </div>

                    <!-- Quick Questions -->
                    <div class="quick-questions" id="quickQuestions">
                        <button class="quick-btn" data-message="Tôi cần laptop giá rẻ">💻 Laptop giá rẻ</button>
                        <button class="quick-btn" data-message="Điện thoại cao cấp">📱 Điện thoại cao cấp</button>
                        <button class="quick-btn" data-message="Tai nghe chất lượng tốt">🎧 Tai nghe tốt</button>
                        <button class="quick-btn" data-message="Sản phẩm Apple">🍎 Apple</button>
                    </div>

                    <!-- Typing Indicator -->
                    <div class="typing-indicator" id="typingIndicator" style="display: none;">
                        <div class="typing-dot"></div>
                        <div class="typing-dot"></div>
                        <div class="typing-dot"></div>
                    </div>

                    <!-- Input Area -->
                    <div class="chatbot-input-area">
                        <input 
                            type="text" 
                            class="chatbot-input" 
                            id="chatbotInput" 
                            placeholder="Hỏi tôi về sản phẩm..."
                            autocomplete="off"
                        >
                        <button class="send-btn" id="sendBtn" title="Gửi">
                            <svg width="20" height="20" viewBox="0 0 24 24" fill="none">
                                <path d="M22 2L11 13" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
                                <path d="M22 2L15 22L11 13L2 9L22 2Z" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                            </svg>
                        </button>
                    </div>
                </div>
            </div>
        `;

        document.body.insertAdjacentHTML('beforeend', widgetHTML);
    }

    attachEvents() {
        // Toggle button
        document.getElementById('chatbotToggle').addEventListener('click', () => this.toggle());
        
        // Close button
        document.getElementById('closeBtn').addEventListener('click', () => this.close());
        
        // Minimize button
        document.getElementById('minimizeBtn').addEventListener('click', () => this.minimize());
        
        // Send button
        document.getElementById('sendBtn').addEventListener('click', () => this.sendMessage());
        
        // Input enter key
        document.getElementById('chatbotInput').addEventListener('keypress', (e) => {
            if (e.key === 'Enter') this.sendMessage();
        });

        // Quick question buttons
        document.querySelectorAll('.quick-btn').forEach(btn => {
            btn.addEventListener('click', (e) => {
                const message = e.target.getAttribute('data-message');
                this.sendQuickMessage(message);
            });
        });
    }

    toggle() {
        this.isOpen = !this.isOpen;
        const window = document.getElementById('chatbotWindow');
        const toggle = document.getElementById('chatbotToggle');
        
        if (this.isOpen) {
            window.style.display = 'flex';
            toggle.classList.add('active');
            this.hideNotificationBadge();
            document.getElementById('chatbotInput').focus();
        } else {
            window.style.display = 'none';
            toggle.classList.remove('active');
        }
    }

    close() {
        this.isOpen = false;
        document.getElementById('chatbotWindow').style.display = 'none';
        document.getElementById('chatbotToggle').classList.remove('active');
    }

    minimize() {
        this.close();
    }

    addWelcomeMessage() {
        const welcomeText = `Xin chào! 👋 Tôi là trợ lý mua sắm AI.

Tôi có thể giúp bạn:
• Tìm sản phẩm phù hợp
• So sánh giá cả
• Đề xuất sản phẩm tương tự
• Tư vấn mua hàng

Hãy hỏi tôi bất cứ điều gì!`;

        this.addMessage(welcomeText, 'bot');
    }

    addMessage(text, sender, products = []) {
        const messagesContainer = document.getElementById('chatbotMessages');
        
        const messageDiv = document.createElement('div');
        messageDiv.className = `chat-message ${sender}`;
        
        const avatarDiv = document.createElement('div');
        avatarDiv.className = 'message-avatar';
        avatarDiv.textContent = sender === 'user' ? '👤' : '🤖';
        
        const contentDiv = document.createElement('div');
        contentDiv.className = 'message-content';
        
        const bubbleDiv = document.createElement('div');
        bubbleDiv.className = 'message-bubble';
        bubbleDiv.style.whiteSpace = 'pre-wrap';
        bubbleDiv.textContent = text;
        
        const timeDiv = document.createElement('div');
        timeDiv.className = 'message-time';
        timeDiv.textContent = this.getCurrentTime();
        
        contentDiv.appendChild(bubbleDiv);
        
        // Add products if any
        if (products && products.length > 0) {
            const productsDiv = this.createProductsDisplay(products);
            contentDiv.appendChild(productsDiv);
        }
        
        contentDiv.appendChild(timeDiv);
        
        messageDiv.appendChild(avatarDiv);
        messageDiv.appendChild(contentDiv);
        
        messagesContainer.appendChild(messageDiv);
        this.scrollToBottom();
    }

    createProductsDisplay(products) {
        const container = document.createElement('div');
        container.className = 'products-container';
        
        products.slice(0, 3).forEach(product => {
            const productCard = document.createElement('div');
            productCard.className = 'product-mini-card';
            productCard.onclick = () => {
                window.location.href = `product-detail.html?id=${product.id}`;
            };
            
            const img = document.createElement('img');
            img.src = product.image_url || 'https://via.placeholder.com/80';
            img.alt = product.name;
            img.onerror = function() {
                this.src = 'https://via.placeholder.com/80?text=No+Image';
            };
            
            const infoDiv = document.createElement('div');
            infoDiv.className = 'product-info';
            
            const name = document.createElement('div');
            name.className = 'product-name';
            name.textContent = product.name;
            
            const price = document.createElement('div');
            price.className = 'product-price';
            price.textContent = this.formatCurrency(parseFloat(product.price));
            
            infoDiv.appendChild(name);
            infoDiv.appendChild(price);
            
            productCard.appendChild(img);
            productCard.appendChild(infoDiv);
            
            container.appendChild(productCard);
        });
        
        return container;
    }

    showTypingIndicator() {
        document.getElementById('typingIndicator').style.display = 'flex';
        this.scrollToBottom();
    }

    hideTypingIndicator() {
        document.getElementById('typingIndicator').style.display = 'none';
    }

    async sendMessage() {
        const input = document.getElementById('chatbotInput');
        const message = input.value.trim();
        
        if (!message) return;
        
        // Disable input
        input.disabled = true;
        document.getElementById('sendBtn').disabled = true;
        
        // Add user message
        this.addMessage(message, 'user');
        input.value = '';
        
        // Hide quick questions after first message
        document.getElementById('quickQuestions').style.display = 'none';
        
        // Show typing indicator
        this.showTypingIndicator();
        
        try {
            const response = await fetch(`${this.apiUrl}/chatbot/message`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    message: message,
                    session_id: this.sessionId
                })
            });
            
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }
            
            const data = await response.json();
            
            // Hide typing indicator
            this.hideTypingIndicator();
            
            // Add bot response
            this.addMessage(data.reply, 'bot', data.products);
            
        } catch (error) {
            console.error('Chatbot error:', error);
            this.hideTypingIndicator();
            this.addMessage('Xin lỗi, tôi gặp lỗi khi xử lý yêu cầu. Vui lòng thử lại!', 'bot');
        } finally {
            // Re-enable input
            input.disabled = false;
            document.getElementById('sendBtn').disabled = false;
            input.focus();
        }
    }

    sendQuickMessage(message) {
        document.getElementById('chatbotInput').value = message;
        this.sendMessage();
    }

    scrollToBottom() {
        const container = document.getElementById('chatbotMessages');
        setTimeout(() => {
            container.scrollTop = container.scrollHeight;
        }, 100);
    }

    showNotificationBadge() {
        document.getElementById('notificationBadge').style.display = 'block';
    }

    hideNotificationBadge() {
        document.getElementById('notificationBadge').style.display = 'none';
    }

    getCurrentTime() {
        const now = new Date();
        return now.toLocaleTimeString('vi-VN', { 
            hour: '2-digit', 
            minute: '2-digit' 
        });
    }

    formatCurrency(price) {
        return new Intl.NumberFormat('vi-VN', {
            style: 'currency',
            currency: 'VND'
        }).format(price);
    }
}

// Initialize chatbot when DOM is ready
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', () => {
        window.aiChatbot = new AIChatbot();
    });
} else {
    window.aiChatbot = new AIChatbot();
}
