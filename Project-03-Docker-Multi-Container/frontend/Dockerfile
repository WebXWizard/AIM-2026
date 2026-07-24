# Stage 1: Serving static web content via Nginx Alpine
FROM nginx:alpine

# Copy custom frontend static assets to default Nginx html root
COPY index.html /usr/share/nginx/html/index.html
COPY style.css /usr/share/nginx/html/style.css

# Expose HTTP port
EXPOSE 80

# Start Nginx web server in foreground
CMD ["nginx", "-g", "daemon off;"]
