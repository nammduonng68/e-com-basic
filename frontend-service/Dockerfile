# Use nginx alpine for lightweight image
FROM nginx:1.27-alpine

# Remove default nginx static assets
RUN rm -rf /usr/share/nginx/html/*

# Copy frontend files to nginx html directory
COPY index.html /usr/share/nginx/html/
COPY login.html /usr/share/nginx/html/
COPY register.html /usr/share/nginx/html/
COPY products.html /usr/share/nginx/html/
COPY product-detail.html /usr/share/nginx/html/
COPY cart.html /usr/share/nginx/html/
COPY orders.html /usr/share/nginx/html/

# Copy CSS and JS directories
COPY css/ /usr/share/nginx/html/css/
COPY js/ /usr/share/nginx/html/js/

# Copy nginx configuration
COPY nginx.conf /etc/nginx/conf.d/default.conf

# Expose port 80
EXPOSE 80

# Start nginx
CMD ["nginx", "-g", "daemon off;"]
