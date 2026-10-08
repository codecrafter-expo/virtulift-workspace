.PHONY: install defs cart browse welcome postpurchase review backinstock winback birthday vip all golive-% clean
install:      ; pip install -r requirements.txt && playwright install chromium
defs:         ; python -m pipeline.build_definitions
cart:         ; python -m pipeline.cli build --flow abandoned_cart
browse:       ; python -m pipeline.cli build --flow browse_abandon
welcome:      ; python -m pipeline.cli build --flow welcome
postpurchase: ; python -m pipeline.cli build --flow post_purchase
review:       ; python -m pipeline.cli build --flow product_review
backinstock:  ; python -m pipeline.cli build --flow back_in_stock
winback:      ; python -m pipeline.cli build --flow winback
birthday:     ; python -m pipeline.cli build --flow birthday
vip:          ; python -m pipeline.cli build --flow vip
all: defs cart browse welcome postpurchase review backinstock winback birthday vip
golive-%:     ; python -m pipeline.cli golive --flow $*
clean:        ; rm -rf build/*.html build/*.png
