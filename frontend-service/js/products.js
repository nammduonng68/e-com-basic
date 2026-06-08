// Products page functionality
let currentPage = 1;
let currentFilters = {
    search: '',
    category: '',
    minPrice: '',
    maxPrice: '',
    sort: ''
};

document.addEventListener('DOMContentLoaded', async () => {
    await loadCategories();
    await loadProducts();
    setupEventListeners();
});

// Setup event listeners
function setupEventListeners() {
    // Search
    document.getElementById('searchBtn').addEventListener('click', () => {
        currentFilters.search = document.getElementById('searchInput').value;
        currentPage = 1;
        loadProducts();
    });
    
    document.getElementById('searchInput').addEventListener('keypress', (e) => {
        if (e.key === 'Enter') {
            currentFilters.search = e.target.value;
            currentPage = 1;
            loadProducts();
        }
    });
    
    // Price filter
    document.getElementById('applyPriceFilter').addEventListener('click', () => {
        currentFilters.minPrice = document.getElementById('minPrice').value;
        currentFilters.maxPrice = document.getElementById('maxPrice').value;
        currentPage = 1;
        loadProducts();
    });
    
    // Sort
    document.getElementById('sortSelect').addEventListener('change', (e) => {
        currentFilters.sort = e.target.value;
        currentPage = 1;
        loadProducts();
    });
    
    // Clear filters
    document.getElementById('clearFilters').addEventListener('click', () => {
        currentFilters = {
            search: '',
            category: '',
            minPrice: '',
            maxPrice: '',
            sort: ''
        };
        currentPage = 1;
        
        document.getElementById('searchInput').value = '';
        document.getElementById('minPrice').value = '';
        document.getElementById('maxPrice').value = '';
        document.getElementById('sortSelect').value = '';
        document.querySelectorAll('input[name="category"]')[0].checked = true;
        
        loadProducts();
    });
}

// Load categories for filter
async function loadCategories() {
    const container = document.getElementById('categoryFilters');
    
    try {
        const categories = await API.get(API_CONFIG.ENDPOINTS.CATEGORIES);
        
        if (categories && categories.length > 0) {
            const categoryOptions = categories.map(category => `
                <label class="filter-option">
                    <input type="radio" name="category" value="${category.id}" onchange="filterByCategory(${category.id})">
                    <span>${category.name}</span>
                </label>
            `).join('');
            
            container.innerHTML += categoryOptions;
        }
    } catch (error) {
        console.error('Error loading categories:', error);
    }
}

// Filter by category
function filterByCategory(categoryId) {
    currentFilters.category = categoryId;
    currentPage = 1;
    loadProducts();
}

// Load products
async function loadProducts() {
    const grid = document.getElementById('productsGrid');
    const emptyState = document.getElementById('emptyState');
    const resultsCount = document.getElementById('resultsCount');
    
    // Show loading
    grid.innerHTML = Array(6).fill(0).map(() => '<div class="product-card skeleton"></div>').join('');
    emptyState.style.display = 'none';
    
    try {
        const params = {
            page: currentPage,
            search: currentFilters.search,
            category: currentFilters.category,
            min_price: currentFilters.minPrice,
            max_price: currentFilters.maxPrice
        };
        
        // Apply sorting
        if (currentFilters.sort) {
            const [field, order] = currentFilters.sort.split('_');
            params.ordering = order === 'desc' ? `-${field}` : field;
        }
        
        const response = await API.get(API_CONFIG.ENDPOINTS.PRODUCTS, params);
        const products = response.results || response;
        const count = response.count || products.length;
        
        if (products && products.length > 0) {
            grid.innerHTML = products.map(product => createProductCard(product)).join('');
            resultsCount.textContent = `Hiển thị ${products.length} trong ${count} sản phẩm`;
            
            // Setup pagination if needed
            if (response.next || response.previous) {
                setupPagination(response);
            }
        } else {
            grid.innerHTML = '';
            emptyState.style.display = 'block';
            resultsCount.textContent = 'Không tìm thấy sản phẩm';
        }
    } catch (error) {
        console.error('Error loading products:', error);
        grid.innerHTML = '';
        emptyState.style.display = 'block';
        resultsCount.textContent = 'Không thể tải sản phẩm';
    }
}

// Create product card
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

// Setup pagination
function setupPagination(response) {
    const pagination = document.getElementById('pagination');
    const prevBtn = document.getElementById('prevPage');
    const nextBtn = document.getElementById('nextPage');
    
    pagination.style.display = 'flex';
    
    prevBtn.disabled = !response.previous;
    nextBtn.disabled = !response.next;
    
    prevBtn.onclick = () => {
        if (response.previous) {
            currentPage--;
            loadProducts();
        }
    };
    
    nextBtn.onclick = () => {
        if (response.next) {
            currentPage++;
            loadProducts();
        }
    };
}

// Add to cart
async function addToCart(productId) {
    await Cart.addItem(productId);
}
