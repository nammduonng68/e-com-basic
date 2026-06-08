// API utilities
const API = {
    // Make API request
    async request(endpoint, options = {}) {
        const isAbsoluteUrl = typeof endpoint === 'string' && /^https?:\/\//i.test(endpoint);
        const url = typeof endpoint === 'string' ? (isAbsoluteUrl ? endpoint : buildUrl(endpoint)) : endpoint;
        
        const headers = {
            'Content-Type': 'application/json',
            ...options.headers
        };
        
        // Add auth token if available
        const token = Auth.getAccessToken();
        if (token) {
            headers['Authorization'] = `Bearer ${token}`;
        }
        
        try {
            const response = await fetch(url, {
                ...options,
                headers
            });
            
            // Handle 401 Unauthorized
            if (response.status === 401) {
                // Try to refresh token
                const refreshed = await this.refreshToken();
                if (refreshed) {
                    // Retry the request
                    headers['Authorization'] = `Bearer ${Auth.getAccessToken()}`;
                    const retryResponse = await fetch(url, {
                        ...options,
                        headers
                    });
                    return await this.handleResponse(retryResponse);
                } else {
                    Auth.logout();
                    throw new Error('Session expired. Please login again.');
                }
            }
            
            return await this.handleResponse(response);
        } catch (error) {
            console.error('API Error:', error);
            throw error;
        }
    },
    
    // Handle response
    async handleResponse(response) {
        const contentType = response.headers.get('content-type');
        const isJson = contentType && contentType.includes('application/json');
        
        const data = isJson ? await response.json() : await response.text();
        
        if (!response.ok) {
            const error = new Error(data.message || data.detail || 'Request failed');
            error.status = response.status;
            error.data = data;
            throw error;
        }
        
        return data;
    },
    
    // Refresh token
    async refreshToken() {
        const refreshToken = Auth.getRefreshToken();
        if (!refreshToken) {
            return false;
        }
        
        try {
            const response = await fetch(buildUrl(API_CONFIG.ENDPOINTS.REFRESH), {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ refresh: refreshToken })
            });
            
            if (response.ok) {
                const data = await response.json();
                Auth.setTokens(data.access, data.refresh);
                return true;
            }
            
            return false;
        } catch (error) {
            console.error('Token refresh error:', error);
            return false;
        }
    },
    
    // GET request
    async get(endpoint, params = {}) {
        const url = buildUrl(endpoint, params);
        return this.request(url, {
            method: 'GET'
        });
    },
    
    // POST request
    async post(endpoint, data = {}) {
        return this.request(endpoint, {
            method: 'POST',
            body: JSON.stringify(data)
        });
    },
    
    // PUT request
    async put(endpoint, data = {}) {
        return this.request(endpoint, {
            method: 'PUT',
            body: JSON.stringify(data)
        });
    },
    
    // PATCH request
    async patch(endpoint, data = {}) {
        return this.request(endpoint, {
            method: 'PATCH',
            body: JSON.stringify(data)
        });
    },
    
    // DELETE request
    async delete(endpoint) {
        return this.request(endpoint, {
            method: 'DELETE'
        });
    }
};

// Cart utilities
const Cart = {
    // Get cart count
    async updateCartBadge() {
        if (!Auth.isAuthenticated()) {
            return;
        }
        
        try {
            const cart = await API.get(API_CONFIG.ENDPOINTS.CART);
            const count = cart.items?.length || 0;
            
            const badge = document.getElementById('cartBadge');
            if (badge) {
                badge.textContent = count;
                badge.style.display = count > 0 ? 'inline-block' : 'none';
            }
        } catch (error) {
            console.error('Error updating cart badge:', error);
        }
    },
    
    // Add to cart
    async addItem(productId, quantity = 1) {
        if (!Auth.isAuthenticated()) {
            showToast('Vui lòng đăng nhập để thêm vào giỏ hàng', 'error');
            setTimeout(() => {
                window.location.href = 'login.html';
            }, 1500);
            return;
        }
        
        try {
            await API.post(API_CONFIG.ENDPOINTS.CART_ITEMS, {
                product_id: productId,
                quantity: quantity
            });
            
            showToast('Đã thêm vào giỏ hàng', 'success');
            await this.updateCartBadge();
            return true;
        } catch (error) {
            showToast(error.message || 'Không thể thêm vào giỏ hàng', 'error');
            return false;
        }
    }
};

// Initialize cart badge on page load
document.addEventListener('DOMContentLoaded', () => {
    Cart.updateCartBadge();
});
