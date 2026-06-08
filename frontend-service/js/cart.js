// Cart page functionality
document.addEventListener('DOMContentLoaded', async () => {
    if (!Auth.requireAuth()) {
        return;
    }
    
    await loadCart();
    setupEventListeners();
});

// Setup event listeners
function setupEventListeners() {
    const checkoutBtn = document.getElementById('checkoutBtn');
    const closeCheckoutModal = document.getElementById('closeCheckoutModal');
    const cancelCheckout = document.getElementById('cancelCheckout');
    const checkoutForm = document.getElementById('checkoutForm');
    
    checkoutBtn.addEventListener('click', () => {
        document.getElementById('checkoutModal').classList.add('active');
    });
    
    closeCheckoutModal.addEventListener('click', () => {
        document.getElementById('checkoutModal').classList.remove('active');
    });
    
    cancelCheckout.addEventListener('click', () => {
        document.getElementById('checkoutModal').classList.remove('active');
    });
    
    checkoutForm.addEventListener('submit', handleCheckout);
}

// Load cart
async function loadCart() {
    const cartContent = document.getElementById('cartContent');
    const emptyCart = document.getElementById('emptyCart');
    const cartItemsList = document.getElementById('cartItemsList');
    
    try {
        const cart = await API.get(API_CONFIG.ENDPOINTS.CART);
        const enrichedItems = await enrichCartItems(cart.items || []);
        const normalizedCart = {
            ...cart,
            items: enrichedItems
        };
        
        if (normalizedCart.items && normalizedCart.items.length > 0) {
            cartContent.style.display = 'grid';
            emptyCart.style.display = 'none';
            
            cartItemsList.innerHTML = normalizedCart.items.map(item => createCartItem(item)).join('');
            updateCartSummary(normalizedCart);
        } else {
            cartContent.style.display = 'none';
            emptyCart.style.display = 'flex';
        }
    } catch (error) {
        console.error('Error loading cart:', error);
        showToast('Không thể tải giỏ hàng', 'error');
    }
}

// Ensure each cart item has a product object for rendering.
async function enrichCartItems(items) {
    return Promise.all(items.map(async (item) => {
        if (item.product && typeof item.product === 'object') {
            return item;
        }

        const productId = item.product_id || item.product?.id;
        if (!productId) {
            return {
                ...item,
                quantity: item.quantity || 1,
                product: {
                    id: 0,
                    name: 'Sản phẩm không xác định',
                    price: 0,
                    image_url: ''
                }
            };
        }

        try {
            const product = await API.get(`${API_CONFIG.ENDPOINTS.PRODUCTS}${productId}/`);
            return {
                ...item,
                quantity: item.quantity || 1,
                product
            };
        } catch (error) {
            console.warn(`Cannot fetch product ${productId} for cart item`, error);
            return {
                ...item,
                quantity: item.quantity || 1,
                product: {
                    id: productId,
                    name: `Sản phẩm #${productId}`,
                    price: 0,
                    image_url: ''
                }
            };
        }
    }));
}

// Create cart item HTML
function createCartItem(item) {
    const product = item.product || {};
    const productId = product.id || item.product_id || 0;
    const quantity = Number(item.quantity || 1);
    const imageUrl = product.image_url || 'https://via.placeholder.com/100';
    const productName = product.name || `Sản phẩm #${productId}`;
    const productPrice = Number(product.price || 0);

    return `
        <div class="cart-item">
            <img src="${imageUrl}" 
                 alt="${productName}" 
                 class="cart-item-image"
                 onerror="this.src='https://via.placeholder.com/100'">
            <div class="cart-item-info">
                <h3 class="cart-item-name">${productName}</h3>
                <p class="cart-item-price">${formatCurrency(productPrice)}</p>
                <div class="cart-item-actions">
                    <div class="quantity-control">
                        <button onclick="updateQuantity(${productId}, ${quantity - 1})">
                            <i class="fas fa-minus"></i>
                        </button>
                        <input type="number" value="${quantity}" readonly>
                        <button onclick="updateQuantity(${productId}, ${quantity + 1})">
                            <i class="fas fa-plus"></i>
                        </button>
                    </div>
                    <button class="remove-item" onclick="removeItem(${productId})">
                        <i class="fas fa-trash"></i>
                    </button>
                </div>
            </div>
        </div>
    `;
}

// Update cart summary
function updateCartSummary(cart) {
    const subtotal = cart.items.reduce((sum, item) => {
        const price = Number(item.product?.price || 0);
        const quantity = Number(item.quantity || 0);
        return sum + (price * quantity);
    }, 0);
    const shipping = subtotal > 500000 ? 0 : 30000;
    const total = subtotal + shipping;
    
    document.getElementById('subtotal').textContent = formatCurrency(subtotal);
    document.getElementById('shipping').textContent = shipping === 0 ? 'Miễn phí' : formatCurrency(shipping);
    document.getElementById('total').textContent = formatCurrency(total);
}

// Update quantity
async function updateQuantity(productId, quantity) {
    if (quantity < 1) {
        return removeItem(productId);
    }
    
    try {
        await API.put(`${API_CONFIG.ENDPOINTS.CART_ITEMS}${productId}/`, { quantity });
        await loadCart();
        await Cart.updateCartBadge();
    } catch (error) {
        showToast('Không thể cập nhật số lượng', 'error');
    }
}

// Remove item
async function removeItem(productId) {
    if (!confirm('Bạn có chắc muốn xóa sản phẩm này?')) {
        return;
    }
    
    try {
        await API.delete(`${API_CONFIG.ENDPOINTS.CART_ITEMS}${productId}/`);
        await loadCart();
        await Cart.updateCartBadge();
        showToast('Đã xóa sản phẩm', 'success');
    } catch (error) {
        showToast('Không thể xóa sản phẩm', 'error');
    }
}

// Handle checkout
async function handleCheckout(e) {
    e.preventDefault();
    
    const fullName = document.getElementById('fullName').value;
    const phone = document.getElementById('phone').value;
    const address = document.getElementById('address').value;
    const paymentMethod = document.getElementById('paymentMethod').value;
    const notes = document.getElementById('notes').value;
    
    const confirmBtn = document.getElementById('confirmCheckout');
    const btnText = confirmBtn.querySelector('.btn-text');
    const btnLoader = confirmBtn.querySelector('.btn-loader');
    const errorDiv = document.getElementById('checkoutError');
    
    errorDiv.style.display = 'none';
    confirmBtn.disabled = true;
    btnText.style.display = 'none';
    btnLoader.style.display = 'inline-flex';
    
    try {
        const orderData = {
            shipping_address: address,
            payment_method: paymentMethod,
            notes: notes
        };
        
        const order = await API.post(API_CONFIG.ENDPOINTS.ORDERS, orderData);
        
        showToast('Đặt hàng thành công!', 'success');
        
        // Redirect to orders page
        setTimeout(() => {
            window.location.href = 'orders.html';
        }, 1500);
        
    } catch (error) {
        errorDiv.textContent = error.message || 'Không thể đặt hàng';
        errorDiv.style.display = 'block';
        
        confirmBtn.disabled = false;
        btnText.style.display = 'inline';
        btnLoader.style.display = 'none';
    }
}
