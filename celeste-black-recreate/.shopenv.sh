set -a
. "/c/Users/keita/OneDrive/Desktop/Claude Code/halara-pipeline/.env"
set +a
API="${SHOPIFY_API_VERSION:-2025-01}"
gql() { curl -s "https://$SHOPIFY_SHOP/admin/api/$API/graphql.json" \
  -H "X-Shopify-Access-Token: $SHOPIFY_ADMIN_TOKEN" \
  -H "Content-Type: application/json" --data-binary @-; }
