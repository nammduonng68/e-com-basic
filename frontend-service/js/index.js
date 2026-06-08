// Home page functionality
document.addEventListener('DOMContentLoaded', async () => {
    await loadCategories();
    await loadFeaturedProducts();
});

// Load categories
async function loadCategories() {
    const grid = document.getElementById('categoriesGrid');
    
    try {
        const categories = await API.get(API_CONFIG.ENDPOINTS.CATEGORIES);
        
        if (categories && categories.length > 0) {
            grid.innerHTML = categories.map(category => `
                <div class="category-card" onclick="window.location.href='products.html?category=${category.id}'">
                    <i class="fas fa-box"></i>
                    <h3>${category.name}</h3>
                    <p>${category.description || ''}</p>
                </div>
            `).join('');
        } else {
            grid.innerHTML = '<p>Không có danh mục nào</p>';
        }
    } catch (error) {
        console.error('Error loading categories:', error);
        grid.innerHTML = '<p>Không thể tải danh mục</p>';
    }
}

// Load featured products
async function loadFeaturedProducts() {
    const grid = document.getElementById('productsGrid');
    
    try {
        const response = await API.get(API_CONFIG.ENDPOINTS.PRODUCTS, { limit: 8 });
        const products = response.results || response;
        
        if (products && products.length > 0) {
            grid.innerHTML = products.map(product => createProductCard(product)).join('');
        } else {
            grid.innerHTML = '<p>Không có sản phẩm nào</p>';
        }
    } catch (error) {
        console.error('Error loading products:', error);
        grid.innerHTML = '<p>Không thể tải sản phẩm</p>';
    }
}

// Create product card HTML
function createProductCard(product) {
    return `
        <div class="product-card" onclick="window.location.href='product-detail.html?id=${product.id}'">
            <img src="${product.image_url || 'https://via.placeholder.com/300'}" 
                 alt="${product.name}" 
                 class="product-image"
                 onerror="this.src='https://via.placeholder.com/300'">
            <div class="product-info">
                <h3 class="product-name">${product.name}</h3>
                <p class="product-description">${product.description || ''}</p>
                <div class="product-footer">
                    <span class="product-price">${formatCurrency(product.price)}</span>
                    <div class="product-actions">
                        <button class="btn btn-primary" onclick="event.stopPropagation(); addToCart(${product.id})">
                            <i class="fas fa-cart-plus"></i>
                        </button>
                    </div>
                </div>
            </div>
        </div>
    `;
}

// Add to cart
async function addToCart(productId) {
    await Cart.addItem(productId);
}
