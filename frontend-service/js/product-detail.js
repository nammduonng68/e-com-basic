// Product detail page functionality
let currentProduct = null;

document.addEventListener('DOMContentLoaded', async () => {
    const urlParams = new URLSearchParams(window.location.search);
    const productId = urlParams.get('id');
    
    if (!productId) {
        window.location.href = 'products.html';
        return;
    }
    
    await loadProductDetail(productId);
    await loadReviews(productId);
    setupEventListeners();
});

// Setup event listeners
function setupEventListeners() {
    const writeReviewBtn = document.getElementById('writeReviewBtn');
    const closeReviewModal = document.getElementById('closeReviewModal');
    const cancelReview = document.getElementById('cancelReview');
    const reviewForm = document.getElementById('reviewForm');
    const starRating = document.getElementById('starRating');
    
    if (writeReviewBtn) {
        writeReviewBtn.addEventListener('click', () => {
            if (!Auth.isAuthenticated()) {
                showToast('Vui lòng đăng nhập để viết đánh giá', 'error');
                setTimeout(() => window.location.href = 'login.html', 1500);
                return;
            }
            document.getElementById('reviewModal').classList.add('active');
        });
    }
    
    if (closeReviewModal) {
        closeReviewModal.addEventListener('click', () => {
            document.getElementById('reviewModal').classList.remove('active');
        });
    }
    
    if (cancelReview) {
        cancelReview.addEventListener('click', () => {
            document.getElementById('reviewModal').classList.remove('active');
        });
    }
    
    // Star rating
    if (starRating) {
        const stars = starRating.querySelectorAll('i');
        stars.forEach((star, index) => {
            star.addEventListener('click', () => {
                const rating = index + 1;
                document.getElementById('rating').value = rating;
                
                stars.forEach((s, i) => {
                    if (i < rating) {
                        s.classList.remove('far');
                        s.classList.add('fas', 'active');
                    } else {
                        s.classList.remove('fas', 'active');
                        s.classList.add('far');
                    }
                });
            });
        });
    }
    
    if (reviewForm) {
        reviewForm.addEventListener('submit', handleReviewSubmit);
    }
}

// Load product detail
async function loadProductDetail(productId) {
    const content = document.getElementById('productDetailContent');
    const breadcrumb = document.getElementById('breadcrumbProduct');
    
    try {
        const product = await API.get(`${API_CONFIG.ENDPOINTS.PRODUCTS}${productId}/`);
        currentProduct = product;
        
        breadcrumb.textContent = product.name;
        
        content.innerHTML = `
            <div class="product-detail-image-container">
                <img src="${product.image_url || 'https://via.placeholder.com/500'}" 
                     alt="${product.name}" 
                     class="product-detail-image"
                     onerror="this.src='https://via.placeholder.com/500'">
            </div>
            <div class="product-detail-info">
                <h1>${product.name}</h1>
                <div class="product-rating">
                    <div class="stars">
                        ${generateStars(product.average_rating || 0)}
                    </div>
                    <span class="rating-count">(${product.review_count || 0} đánh giá)</span>
                </div>
                <div class="product-detail-price">${formatCurrency(product.price)}</div>
                <div class="product-detail-description">
                    <p>${product.description || 'Không có mô tả'}</p>
                </div>
                <div class="product-meta">
                    <div class="meta-item">
                        <span class="meta-label">Danh mục:</span>
                        <span class="meta-value">${product.category_name || 'N/A'}</span>
                    </div>
                    <div class="meta-item">
                        <span class="meta-label">Tình trạng:</span>
                        <span class="meta-value">${product.stock > 0 ? 'Còn hàng' : 'Hết hàng'}</span>
                    </div>
                    <div class="meta-item">
                        <span class="meta-label">Kho:</span>
                        <span class="meta-value">${product.stock || 0} sản phẩm</span>
                    </div>
                </div>
                <div class="product-detail-actions">
                    <button class="btn btn-primary btn-large" onclick="addToCart(${product.id})" ${product.stock <= 0 ? 'disabled' : ''}>
                        <i class="fas fa-cart-plus"></i>
                        Thêm vào giỏ hàng
                    </button>
                    <button class="btn btn-outline btn-large" onclick="window.location.href='products.html'">
                        <i class="fas fa-arrow-left"></i>
                        Quay lại
                    </button>
                </div>
            </div>
        `;
    } catch (error) {
        console.error('Error loading product:', error);
        content.innerHTML = '<p>Không thể tải thông tin sản phẩm</p>';
        showToast('Không thể tải thông tin sản phẩm', 'error');
    }
}

// Generate stars HTML
function generateStars(rating) {
    let stars = '';
    for (let i = 1; i <= 5; i++) {
        if (i <= rating) {
            stars += '<i class="fas fa-star"></i>';
        } else if (i - 0.5 <= rating) {
            stars += '<i class="fas fa-star-half-alt"></i>';
        } else {
            stars += '<i class="far fa-star"></i>';
        }
    }
    return stars;
}

// Load reviews
async function loadReviews(productId) {
    const reviewsList = document.getElementById('reviewsList');
    const emptyReviews = document.getElementById('emptyReviews');
    
    try {
        const response = await API.get(API_CONFIG.ENDPOINTS.REVIEWS, { product_id: productId });
        const reviews = response.results || response;
        
        if (reviews && reviews.length > 0) {
            reviewsList.innerHTML = reviews.map(review => createReviewCard(review)).join('');
            emptyReviews.style.display = 'none';
        } else {
            reviewsList.innerHTML = '';
            emptyReviews.style.display = 'flex';
        }
    } catch (error) {
        console.error('Error loading reviews:', error);
        reviewsList.innerHTML = '';
        emptyReviews.style.display = 'flex';
    }
}

// Create review card
function createReviewCard(review) {
    const initial = review.user_name ? review.user_name.charAt(0).toUpperCase() : 'U';
    
    return `
        <div class="review-card">
            <div class="review-header">
                <div class="review-author">
                    <div class="review-avatar">${initial}</div>
                    <div class="review-author-info">
                        <h4>${review.user_name || 'Anonymous'}</h4>
                        <div class="review-date">${formatDate(review.created_at)}</div>
                    </div>
                </div>
                <div class="review-rating">
                    ${generateStars(review.rating)}
                </div>
            </div>
            <p class="review-comment">${review.comment}</p>
        </div>
    `;
}

// Handle review submit
async function handleReviewSubmit(e) {
    e.preventDefault();
    
    const rating = document.getElementById('rating').value;
    const comment = document.getElementById('reviewComment').value;
    const submitBtn = document.getElementById('submitReview');
    const btnText = submitBtn.querySelector('.btn-text');
    const btnLoader = submitBtn.querySelector('.btn-loader');
    const errorDiv = document.getElementById('reviewError');
    
    if (!rating) {
        errorDiv.textContent = 'Vui lòng chọn số sao đánh giá';
        errorDiv.style.display = 'block';
        return;
    }
    
    errorDiv.style.display = 'none';
    submitBtn.disabled = true;
    btnText.style.display = 'none';
    btnLoader.style.display = 'inline-flex';
    
    try {
        await API.post(API_CONFIG.ENDPOINTS.REVIEWS, {
            product_id: currentProduct.id,
            rating: parseInt(rating),
            comment: comment
        });
        
        showToast('Đã gửi đánh giá', 'success');
        document.getElementById('reviewModal').classList.remove('active');
        document.getElementById('reviewForm').reset();
        
        // Reset star rating
        const stars = document.querySelectorAll('#starRating i');
        stars.forEach(s => {
            s.classList.remove('fas', 'active');
            s.classList.add('far');
        });
        document.getElementById('rating').value = '';
        
        // Reload reviews and product detail
        await loadReviews(currentProduct.id);
        await loadProductDetail(currentProduct.id);
        
    } catch (error) {
        errorDiv.textContent = error.message || 'Không thể gửi đánh giá';
        errorDiv.style.display = 'block';
    } finally {
        submitBtn.disabled = false;
        btnText.style.display = 'inline';
        btnLoader.style.display = 'none';
    }
}

// Add to cart
async function addToCart(productId) {
    await Cart.addItem(productId);
}
