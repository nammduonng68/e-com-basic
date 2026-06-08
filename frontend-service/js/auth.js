// Authentication utilities
const Auth = {
    // Get access token
    getAccessToken() {
        return localStorage.getItem(STORAGE_KEYS.ACCESS_TOKEN);
    },
    
    // Get refresh token
    getRefreshToken() {
        return localStorage.getItem(STORAGE_KEYS.REFRESH_TOKEN);
    },
    
    // Set tokens
    setTokens(accessToken, refreshToken) {
        localStorage.setItem(STORAGE_KEYS.ACCESS_TOKEN, accessToken);
        if (refreshToken) {
            localStorage.setItem(STORAGE_KEYS.REFRESH_TOKEN, refreshToken);
        }
    },
    
    // Get user data
    getUserData() {
        const data = localStorage.getItem(STORAGE_KEYS.USER_DATA);
        return data ? JSON.parse(data) : null;
    },
    
    // Set user data
    setUserData(userData) {
        localStorage.setItem(STORAGE_KEYS.USER_DATA, JSON.stringify(userData));
    },
    
    // Check if user is authenticated
    isAuthenticated() {
        return !!this.getAccessToken();
    },
    
    // Logout
    logout() {
        localStorage.removeItem(STORAGE_KEYS.ACCESS_TOKEN);
        localStorage.removeItem(STORAGE_KEYS.REFRESH_TOKEN);
        localStorage.removeItem(STORAGE_KEYS.USER_DATA);
        window.location.href = 'login.html';
    },
    
    // Require authentication
    requireAuth() {
        if (!this.isAuthenticated()) {
            window.location.href = 'login.html';
            return false;
        }
        return true;
    },
    
    // Update UI based on auth status
    updateUI() {
        const userMenu = document.getElementById('userMenu');
        const authButtons = document.getElementById('authButtons');
        const userName = document.getElementById('userName');
        
        if (this.isAuthenticated()) {
            const userData = this.getUserData();
            if (userMenu && authButtons && userName) {
                userMenu.style.display = 'block';
                authButtons.style.display = 'none';
                userName.textContent = userData?.username || userData?.email || 'User';
            }
            
            // Setup logout button
            const logoutBtn = document.getElementById('logoutBtn');
            if (logoutBtn) {
                logoutBtn.addEventListener('click', (e) => {
                    e.preventDefault();
                    this.logout();
                });
            }
        } else {
            if (userMenu && authButtons) {
                userMenu.style.display = 'none';
                authButtons.style.display = 'flex';
            }
        }
    }
};

// Initialize auth UI on page load
document.addEventListener('DOMContentLoaded', () => {
    Auth.updateUI();
});
