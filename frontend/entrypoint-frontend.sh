#!/bin/sh
set -e

# Generate htpasswd if ADMIN_USER and ADMIN_PASSWORD are provided
if [ -n "$ADMIN_USER" ] && [ -n "$ADMIN_PASSWORD" ]; then
    echo "Updating .htpasswd from environment variables..."
    # Use python to generate the apache-style hash
    python3 -c "import crypt; print('$ADMIN_USER:' + crypt.crypt('$ADMIN_PASSWORD', crypt.mksalt(crypt.METHOD_MD5)))" > /etc/nginx/.htpasswd
    echo ".htpasswd updated successfully."
fi

# Execute the original Nginx entrypoint
exec /docker-entrypoint.sh nginx -g "daemon off;"
