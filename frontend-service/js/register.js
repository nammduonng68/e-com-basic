// Register page functionality
document.addEventListener('DOMContentLoaded', () => {
    // Redirect if already logged in
    if (Auth.isAuthenticated()) {
        window.location.href = 'index.html';
        return;
    }
    
    const form = document.getElementById('registerForm');
    const togglePassword = document.getElementById('togglePassword');
    const toggleConfirmPassword = document.getElementById('toggleConfirmPassword');
    const passwordInput = document.getElementById('password');
    const confirmPasswordInput = document.getElementById('confirmPassword');
    
    // Toggle password visibility
    togglePassword.addEventListener('click', () => {
        const type = passwordInput.type === 'password' ? 'text' : 'password';
        passwordInput.type = type;
        togglePassword.querySelector('i').classList.toggle('fa-eye');
        togglePassword.querySelector('i').classList.toggle('fa-eye-slash');
    });
    
    toggleConfirmPassword.addEventListener('click', () => {
        const type = confirmPasswordInput.type === 'password' ? 'text' : 'password';
        confirmPasswordInput.type = type;
        toggleConfirmPassword.querySelector('i').classList.toggle('fa-eye');
        toggleConfirmPassword.querySelector('i').classList.toggle('fa-eye-slash');
    });
    
    // Handle form submission
    form.addEventListener('submit', async (e) => {
        e.preventDefault();
        
        const username = document.getElementById('username').value;
        const email = document.getElementById('email').value;
        const password = document.getElementById('password').value;
        const confirmPassword = document.getElementById('confirmPassword').value;
        const errorMessage = document.getElementById('errorMessage');
        const successMessage = document.getElementById('successMessage');
        const registerBtn = document.getElementById('registerBtn');
        const btnText = registerBtn.querySelector('.btn-text');
        const btnLoader = registerBtn.querySelector('.btn-loader');
        
        // Clear previous messages
        errorMessage.style.display = 'none';
        successMessage.style.display = 'none';
        
        // Validate passwords match
        if (password !== confirmPassword) {
            errorMessage.textContent = 'Mật khẩu xác nhận không khớp';
            errorMessage.style.display = 'block';
            return;
        }
        
        // Disable button and show loader
        registerBtn.disabled = true;
        btnText.style.display = 'none';
        btnLoader.style.display = 'inline-flex';
        
        try {
            await API.post(API_CONFIG.ENDPOINTS.REGISTER, {
                username,
                email,
                password
            });
            
            successMessage.textContent = 'Đăng ký thành công! Đang chuyển đến trang đăng nhập...';
            successMessage.style.display = 'block';
            
            showToast('Đăng ký thành công!', 'success');
            
            // Redirect to login page
            setTimeout(() => {
                window.location.href = 'login.html';
            }, 2000);
            
        } catch (error) {
            let errorText = 'Đăng ký thất bại';
            
            if (error.data) {
                if (error.data.email) {
                    errorText = 'Email đã được sử dụng';
                } else if (error.data.username) {
                    errorText = 'Tên đăng nhập đã được sử dụng';
                } else if (error.data.password) {
                    errorText = error.data.password[0] || 'Mật khẩu không hợp lệ';
                } else {
                    errorText = error.message;
                }
            }
            
            errorMessage.textContent = errorText;
            errorMessage.style.display = 'block';
            
            // Re-enable button
            registerBtn.disabled = false;
            btnText.style.display = 'inline';
            btnLoader.style.display = 'none';
        }
    });
});
