# Prepared test: AutoDS monitoring defaults during connection

Status: NOT EXECUTED. Requires a narrow exception to the user's instruction that monitoring remain OFF throughout. No support contact.

## Exact target to create if authorized

- New Shopify product titled `INTERNAL QA - AutoDS OFF connection test - 2026-10-20`.
- Status `DRAFT`, unpublished to every sales channel.
- Two variants: Black / Small-Medium and Black / Large-X-Large.
- Both priced $49.95; no inventory quantity added, no selling channel publication.
- Supplier children: SINOPHANT Full Length Black Small-Medium `B0CKZ4X9Z2` and Full Length Black Large-X-Large `B0CKZ4ZWYG`.
- The existing UltraSculpt product `8021469331507` and its 96 variants are not the test target.

## Bounded execution

1. Preserve the new draft's ID and before-state. Verify Amazon US price and stock monitoring defaults OFF.
2. Wait for the new draft to appear in Untracked Products. Do not run another store-wide resync, change permissions, reconnect the store, or publish the draft as a workaround. If it cannot be found, stop and report the limitation.
3. Map both exact supplier children in the same Untracked → Connect flow used by the live target.
4. Submit Connect only for the unpublished test product. **This is the requested exception: despite OFF defaults, AutoDS may turn monitoring ON during this test connection.**
5. Inspect both product-level flags immediately. If either is ON, set it OFF and verify. Record whether prices, inventory tracking/policy, title, media or status changed.
6. Keep the test unpublished. Stop if the connection might publish it or touch another product. Do not purchase, fulfill, create orders, or contact support.
7. Do not use one successful test as proof of every future behavior. Use the result to decide whether the live flow has adequate evidence to proceed under the user's OFF requirement; if the test enables monitoring, leave the live target unconnected.

No test product has been created and no test connection has been submitted.
