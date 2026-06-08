// Orders page functionality
let currentStatus = 'all';

document.addEventListener('DOMContentLoaded', async () => {
    if (!Auth.requireAuth()) {
        return;
    }
    
    await loadOrders();
    setupEventListeners();
});

// Setup event listeners
function setupEventListeners() {
    const filterBtns = document.querySelectorAll('.filter-btn');
    
    filterBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            filterBtns.forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            currentStatus = btn.dataset.status;
            loadOrders();
        });
    });
    
    const closeModal = document.getElementById('closeOrderModal');
    if (closeModal) {
        closeModal.addEventListener('click', () => {
            document.getElementById('orderDetailModal').classList.remove('active');
        });
    }
}

// Load orders
async function loadOrders() {
    const ordersList = document.getElementById('ordersList');
    const emptyOrders = document.getElementById('emptyOrders');
    
    // Show loading
    ordersList.innerHTML = Array(2).fill(0).map(() => '<div class="order-card skeleton"></div>').join('');
    emptyOrders.style.display = 'none';
    
    try {
        const params = currentStatus !== 'all' ? { status: currentStatus } : {};
        const response = await API.get(API_CONFIG.ENDPOINTS.ORDERS, params);
        const orders = response.results || response;
        
        if (orders && orders.length > 0) {
            ordersList.innerHTML = orders.map(order => createOrderCard(order)).join('');
        } else {
            ordersList.innerHTML = '';
            emptyOrders.style.display = 'flex';
        }
    } catch (error) {
        console.error('Error loading orders:', error);
        ordersList.innerHTML = '';
        emptyOrders.style.display = 'flex';
        showToast('Không thể tải đơn hàng', 'error');
    }
}

// Create order card
function createOrderCard(order) {
    const statusClass = `status-${order.status}`;
    const statusText = getStatusText(order.status);
    
    // Use total_price from backend (not total_amount)
    const totalPrice = parseFloat(order.total_price || order.total_amount || 0);
    
    return `
        <div class="order-card">
            <div class="order-header">
                <div>
                    <div class="order-id">Đơn hàng #${order.id}</div>
                    <div class="order-date">${formatDate(order.created_at)}</div>
                </div>
                <span class="order-status ${statusClass}">${statusText}</span>
            </div>
            <div class="order-items">
                ${order.items.slice(0, 3).map(item => {
                    // Backend returns price_at_purchase, not price - parse as number
                    const itemPrice = parseFloat(item.price_at_purchase || item.price || 0);
                    const productName = item.product_name || `Sản phẩm #${item.product_id}`;
                    const productImage = item.product_image || 'https://via.placeholder.com/60';
                    
                    return `
                        <div class="order-item">
                            <img src="${productImage}" 
                                 alt="${productName}" 
                                 class="order-item-image"
                                 onerror="this.src='https://via.placeholder.com/60'">
                            <div class="order-item-info">
                                <div class="order-item-name">${productName}</div>
                                <div class="order-item-details">
                                    Số lượng: ${item.quantity} × ${formatCurrency(itemPrice)}
                                </div>
                            </div>
                        </div>
                    `;
                }).join('')}
                ${order.items.length > 3 ? `<p>Và ${order.items.length - 3} sản phẩm khác...</p>` : ''}
            </div>
            <div class="order-footer">
                <div class="order-total">Tổng: ${formatCurrency(totalPrice)}</div>
                <div class="order-actions">
                    <button class="btn btn-outline" onclick="viewOrderDetail(${order.id})">
                        Chi tiết
                    </button>
                    ${order.status === 'pending' ? `
                        <button class="btn btn-outline" style="color: var(--danger-color); border-color: var(--danger-color);" 
                                onclick="cancelOrder(${order.id})">
                            Hủy đơn
                        </button>
                    ` : ''}
                </div>
            </div>
        </div>
    `;
}

// Get status text
function getStatusText(status) {
    const statusMap = {
        'pending': 'Chờ xác nhận',
        'processing': 'Đang xử lý',
        'shipped': 'Đang giao',
        'delivered': 'Đã giao',
        'cancelled': 'Đã hủy'
    };
    return statusMap[status] || status;
}

// View order detail
async function viewOrderDetail(orderId) {
    const modal = document.getElementById('orderDetailModal');
    const content = document.getElementById('orderDetailContent');
    
    modal.classList.add('active');
    content.innerHTML = '<div class="skeleton" style="height: 300px;"></div>';
    
    try {
        const order = await API.get(`${API_CONFIG.ENDPOINTS.ORDERS}${orderId}/`);
        
        // Use total_price from backend (not total_amount) - parse as number
        const totalPrice = parseFloat(order.total_price || order.total_amount || 0);
        
        content.innerHTML = `
            <div class="order-detail">
                <div class="order-detail-header">
                    <h3>Đơn hàng #${order.id}</h3>
                    <span class="order-status status-${order.status}">${getStatusText(order.status)}</span>
                </div>
                
                <div class="order-detail-section">
                    <h4>Thông tin đơn hàng</h4>
                    <div class="meta-item">
                        <span class="meta-label">Ngày đặt:</span>
                        <span class="meta-value">${formatDate(order.created_at)}</span>
                    </div>
                    <div class="meta-item">
                        <span class="meta-label">Phương thức thanh toán:</span>
                        <span class="meta-value">${order.payment_method}</span>
                    </div>
                    <div class="meta-item">
                        <span class="meta-label">Địa chỉ giao hàng:</span>
                        <span class="meta-value">${order.shipping_address}</span>
                    </div>
                    ${order.notes ? `
                        <div class="meta-item">
                            <span class="meta-label">Ghi chú:</span>
                            <span class="meta-value">${order.notes}</span>
                        </div>
                    ` : ''}
                </div>
                
                <div class="order-detail-section">
                    <h4>Sản phẩm</h4>
                    ${order.items.map(item => {
                        // Backend returns price_at_purchase, not price - parse as number
                        const itemPrice = parseFloat(item.price_at_purchase || item.price || 0);
                        const productName = item.product_name || `Sản phẩm #${item.product_id}`;
                        const productImage = item.product_image || 'https://via.placeholder.com/60';
                        
                        return `
                            <div class="order-item">
                                <img src="${productImage}" 
                                     alt="${productName}" 
                                     class="order-item-image"
                                     onerror="this.src='https://via.placeholder.com/60'">
                                <div class="order-item-info">
                                    <div class="order-item-name">${productName}</div>
                                    <div class="order-item-details">
                                        ${item.quantity} × ${formatCurrency(itemPrice)} = ${formatCurrency(item.quantity * itemPrice)}
                                    </div>
                                </div>
                            </div>
                        `;
                    }).join('')}
                </div>
                
                <div class="order-detail-section">
                    <div class="summary-row">
                        <span>Tạm tính:</span>
                        <span>${formatCurrency(totalPrice)}</span>
                    </div>
                    <div class="summary-row">
                        <span>Phí vận chuyển:</span>
                        <span>0đ</span>
                    </div>
                    <div class="summary-divider"></div>
                    <div class="summary-row summary-total">
                        <span>Tổng cộng:</span>
                        <span>${formatCurrency(totalPrice)}</span>
                    </div>
                </div>
            </div>
        `;
    } catch (error) {
        content.innerHTML = '<p>Không thể tải chi tiết đơn hàng</p>';
        showToast('Không thể tải chi tiết đơn hàng', 'error');
    }
}

// Cancel order
async function cancelOrder(orderId) {
    if (!confirm('Bạn có chắc muốn hủy đơn hàng này?')) {
        return;
    }
    
    try {
        await API.post(`${API_CONFIG.ENDPOINTS.ORDERS}${orderId}/cancel/`);
        showToast('Đã hủy đơn hàng', 'success');
        await loadOrders();
    } catch (error) {
        showToast(error.message || 'Không thể hủy đơn hàng', 'error');
    }
}
