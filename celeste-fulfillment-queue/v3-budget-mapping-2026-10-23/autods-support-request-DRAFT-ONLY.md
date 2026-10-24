# AutoDS technical question: DO NOT SEND

The user explicitly instructed on October 23, 2026: never contact AutoDS. This draft is retired and retained only as historical research. No message was sent. Do not use it to initiate support contact.

Please answer this as a read-only technical investigation. Do not change any store, product, mapping, monitoring setting or plan; do not run a connection test or create a listing.

Store ID: 4670160. Existing Shopify product ID: 8021469331507. AutoDS untracked product ID: 6ad720133fe260759e51e399. The product has 96 existing variants to map to several Amazon US suppliers.

Stock Monitoring and Price Monitoring must remain OFF for every variant from the instant a connection is created, without even a temporary enabled state. Supplier defaults are already OFF. A prior import in this account showed enabled product flags despite disabled supplier defaults, so a connect-then-disable procedure is not acceptable.

The manual connection preview has no monitoring controls. Your documented untracked-products CSV columns are ProductId, BuyId, Supplier, SupplierRegion and VariantSKU; neither monitoring flag is documented. We have not uploaded a CSV or submitted Connect.

1. Is there a supported way to attach these existing variant IDs and supplier children while atomically setting both monitoring flags to false before any monitoring job or Shopify inventory/price write can occur?
2. If so, please provide the exact supported procedure or documented API/CSV schema, including the product/variant-level flag behavior and whether a background job can run before the flags are persisted.
3. If not, can your engineering team provide a no-monitoring connection path? Please explain feasibility only; do not perform it or test it without our separate approval.
4. Will the method preserve all 96 Shopify variant IDs and their existing storefront/shipping behavior, and permit different Amazon source listings for different variants?

Do not recommend enabling monitoring, connecting and disabling it afterward, reimporting a replacement listing, changing the subscription, or using an order connection as a workaround.
