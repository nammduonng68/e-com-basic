// API Configuration
const API_CONFIG = {
    // Sử dụng Gateway URL - tất cả requests đi qua port 8080
    BASE_URL: 'http://localhost:8080',
    ENDPOINTS: {
        // Auth endpoints
        REGISTER: '/auth/register/',
        LOGIN: '/auth/login/',
        REFRESH: '/auth/refresh/',
        ME: '/users/me/',
        
        // Products endpoints
        PRODUCTS: '/products/',
        CATEGORIES: '/categories/',
        
        // Cart endpoints
        CART: '/cart/',
        CART_ITEMS: '/cart/items/',
        
        // Orders endpoints
        ORDERS: '/orders/',
        
        // Payments endpoints
        PAYMENTS_CREATE: '/payments/create/',
        PAYMENTS_STATUS: '/payments/status/',
        
        // Shipping endpoints
        SHIPPING: '/shipping/',
        SHIPPING_TRACKING: '/shipping/tracking/',
        
        // Reviews endpoints
        REVIEWS: '/reviews/'
    }
};

// Storage Keys
const STORAGE_KEYS = {
    ACCESS_TOKEN: 'access_token',
    REFRESH_TOKEN: 'refresh_token',
    USER_DATA: 'user_data'
};

// Helper function to build full URL
function buildUrl(endpoint, params = {}) {
    let url = API_CONFIG.BASE_URL + endpoint;
    
    const queryString = Object.keys(params)
        .filter(key => params[key] !== null && params[key] !== undefined)
        .map(key => `${encodeURIComponent(key)}=${encodeURIComponent(params[key])}`)
        .join('&');
    
    if (queryString) {
        url += '?' + queryString;
    }
    
    return url;
}

// Format currency
function formatCurrency(amount) {
    return new Intl.NumberFormat('vi-VN', {
        style: 'currency',
        currency: 'VND'
    }).format(amount);
}

// Format date
function formatDate(dateString) {
    const date = new Date(dateString);
    return new Intl.DateTimeFormat('vi-VN', {
        year: 'numeric',
        month: 'long',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
    }).format(date);
}

// Show toast notification
function showToast(message, type = 'info') {
    // Create toast element
    const toast = document.createElement('div');
    toast.className = `toast toast-${type}`;
    toast.textContent = message;
    toast.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        padding: 1rem 1.5rem;
        background: ${type === 'success' ? '#10b981' : type === 'error' ? '#ef4444' : '#3b82f6'};
        color: white;
        border-radius: 0.5rem;
        box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1);
        z-index: 10000;
        animation: slideIn 0.3s ease-out;
    `;
    
    document.body.appendChild(toast);
    
    // Remove after 3 seconds
    setTimeout(() => {
        toast.style.animation = 'slideOut 0.3s ease-out';
        setTimeout(() => toast.remove(), 300);
    }, 3000);
}

// Add animations
const style = document.createElement('style');
style.textContent = `
    @keyframes slideIn {
        from {
            transform: translateX(100%);
            opacity: 0;
        }
        to {
            transform: translateX(0);
            opacity: 1;
        }
    }
    
    @keyframes slideOut {
        from {
            transform: translateX(0);
            opacity: 1;
        }
        to {
            transform: translateX(100%);
            opacity: 0;
        }
    }
`;
document.head.appendChild(style);
