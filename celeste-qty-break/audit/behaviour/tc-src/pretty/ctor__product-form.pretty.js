class ProductForm extends HTMLElement {
  constructor() {
    super(), this.cart = document.querySelector("cart-notification") || document.querySelector("cart-drawer"), this.isSubmitting = !1
  }
  connectedCallback() {
    this.init()
  }
  get submitSpinner() {
    return this.submitButton?.querySelector(".loading__spinner") || this.querySelector(".loading__spinner")
  }
  init() {
    this.submitButton = this.querySelector('[type="submit"]'), this.form = this.querySelector("form.js-product-form"), this.bundleBuilder = this.querySelector("[data-bundle-builder]"), this.bundleBuilderStatus = this.querySelector("[data-bundle-builder-status]"), this.bundleBuilderSlots = Array.from(this.querySelectorAll("[data-bundle-slot]")), this.productInfo = this.closest("product-info"), this.productInfo || (this.productInfo = this.closest("quick-add-product-info")), this.productInfo && this.form && (this.form.addEventListener("submit", this.onSubmitHandler.bind(this)), this.renderBundleBuilderState(), this.addEventListener("click", e => {
      this.submitButton.disabled && this.productInfo.querySelector("variant-selects input:checked") === null && (this.productInfo.querySelector("variant-selects").classList.add("highlight-me"), setTimeout(() => this.productInfo.querySelector("variant-selects").classList.remove("highlight-me"), 500))
    }))
  }
  getActiveQuantitySelector() {
    if (!this.productInfo) return null;
    const selectors = Array.from(this.productInfo.querySelectorAll("pdp-quantity-selector"));
    return selectors.find(selector => selector.style.display !== "none") || selectors[0] || null
  }
  getQuantityValue() {
    if (!this.productInfo) return "1";
    const quantitySelector = this.getActiveQuantitySelector();
    if (!quantitySelector) return "1";
    const checkedQuantity = quantitySelector.querySelector('input[name="quantity"]:checked');
    return checkedQuantity ? checkedQuantity.value : quantitySelector.querySelector('select[name="quantity"]')?.value || "1"
  }
  resetQuantitySelector() {
    if (!this.productInfo) return;
    const pdpQuantitySelector = this.getActiveQuantitySelector();
    if (!pdpQuantitySelector) return;
    const defaultRadio = pdpQuantitySelector.querySelector('input[name="quantity"][value="1"]');
    if (defaultRadio) {
      defaultRadio.checked = !0, defaultRadio.dispatchEvent(new Event("change", {
        bubbles: !0
      }));
      return
    }
    const select = pdpQuantitySelector.querySelector('select[name="quantity"]');
    select && (select.selectedIndex = 0, select.dispatchEvent(new Event("change", {
      bubbles: !0
    })))
  }
  getEligiblePostAtcModal() {
    if (window.postAtcModal !== !0) return null;
    const isFullPdpPage = this.productInfo?.dataset.updateUrl === "true",
      isMenuWithPdpEmbed = this.closest("menu-with-pdp") !== null,
      isQuickAddPopup = this.closest(".quick-modal") !== null;
    return !(isFullPdpPage || isMenuWithPdpEmbed) || isQuickAddPopup ? null : document.querySelector("pdp-post-atc-modal")
  }
  async onSubmitHandler(evt) {
    if (evt.preventDefault(), this.submitButton.getAttribute("aria-disabled") === "true" || this.isSubmitting) return;
    if (this.productInfo?.dataset.bundleMode === "true") {
      this.handleBundleSubmit();
      return
    }
    const variantIdToAdd = Number(this.form.querySelector('input[name="id"]')?.value || 0);
    console.log("%c[ATC] adding to cart", "color: limegreen; font-weight: bold;", {
      productId: Number(this.productInfo?.dataset.productId) || null,
      productHandle: this.productInfo?.dataset.productHandle || null,
      productTitle: this.productInfo?.dataset.productTitle || null,
      variantId: variantIdToAdd,
      selectedSize: this.productInfo?.dataset.selectedSize || null,
      packSize: this.productInfo?.dataset.productPackSize || null,
      colorPack: this.productInfo?.dataset.colorPack || null
    }), this.isSubmitting = !0, this.submitButton.setAttribute("aria-disabled", !0), this.submitButton.setAttribute("aria-busy", "true"), this.submitButton.classList.add("loading"), this.submitSpinner?.classList.remove("hidden");
    const config = fetchConfig("javascript");
    config.headers["X-Requested-With"] = "XMLHttpRequest", delete config.headers["Content-Type"];
    const formData = new FormData(this.form);
    let quantity = 1,
      packSize = "";
    const insiderClubUpsell = this.productInfo.querySelector('input[name="insider-club-upsell"]');
    if (this.productInfo) {
      if (quantity = this.getQuantityValue(), packSize = this.productInfo.dataset.productPackSize, formData.append("properties[_cart_source]", this.productInfo.dataset.pageType === "bundle builder" ? "AMSM" : packSize === "Single" ? "PDP Singles" : "PDP Curated Pack"), formData.append("properties[_style_number]", this.productInfo.dataset.styleNumber ? this.productInfo.dataset.styleNumber : ""), formData.append("properties[_sku_id]", this.productInfo.dataset.sku ? this.productInfo.dataset.sku : ""), formData.append("properties[_variant_id]", this.productInfo.dataset.variantId ? this.productInfo.dataset.variantId : ""), this.productInfo.dataset.liveStream && !formData.has("properties[_live_stream]") && formData.append("properties[_live_stream]", this.productInfo.dataset.liveStream), insiderClubUpsell && insiderClubUpsell.checked) {
        const propertiesToDelete = [],
          propertiesToAppend = [];
        for (const pair of formData.entries()) pair[0].indexOf("properties") === 0 ? (propertiesToDelete.push(pair[0]), propertiesToAppend.push({
          key: pair[0].replace("properties", "items[0][properties]"),
          value: pair[1]
        })) : pair[0].indexOf("id") === 0 ? (propertiesToDelete.push(pair[0]), propertiesToAppend.push({
          key: "items[0][id]",
          value: pair[1]
        })) : pair[0].indexOf("quantity") === 0 && (propertiesToDelete.push(pair[0]), propertiesToAppend.push({
          key: "items[0][quantity]",
          value: pair[1]
        }));
        propertiesToDelete.forEach(p => {
          formData.delete(p)
        }), propertiesToAppend.forEach(p => {
          formData.append(p.key, p.value)
        }), formData.append("items[1][id]", insiderClubUpsell.value), insiderClubUpsell.dataset.sellingPlan && formData.append("items[1][selling_plan]", insiderClubUpsell.dataset.sellingPlan), formData.append("items[1][quantity]", 1)
      }
      this.productInfo.dataset.isRebuyRecommendation === "true" && (formData.append("properties[_source]", "Rebuy"), formData.append("properties[_attribution]", "Product Recommendations"), formData.append("properties[_widget_id]", this.productInfo.dataset.ruleId))
    }
    this.closest(".quick-modal") && this.closest(".quick-modal").classList.remove("active");
    const isClearance = this.productInfo?.dataset.productClearance === "true",
      isClearancePageQuickAdd = isClearance && this.productInfo?.dataset.showOnlyClearance === "true" && document.querySelector("clearance-v3-flow, sale-page-flow") !== null,
      postAtcModal = this.getEligiblePostAtcModal(),
      showPostAtcModal = postAtcModal !== null;
    isClearance && document.dispatchEvent(new CustomEvent("clearanceatcstart", {
      bubbles: !0,
      detail: {
        productTitle: this.productInfo?.dataset.productTitle || "",
        quantity: Number.parseInt(quantity || 1, 10)
      }
    })), this.cart && (!isClearancePageQuickAdd && !showPostAtcModal && (this.cart.setLineItemSkeleton(), this.cart.open()), formData.append("sections", this.cart.getSectionsToRender().map(section => section.id)), formData.append("sections_url", window.location.pathname), this.cart.setActiveElement(document.activeElement)), showPostAtcModal && postAtcModal.open({
      title: this.productInfo.dataset.productTitle,
      size: this.productInfo.dataset.selectedSize,
      priceFormatted: this.productInfo.dataset.productPriceFormatted,
      image: this.productInfo.querySelector(".liquid-pdp__gallery-main img")?.src || "",
      productId: this.productInfo.dataset.productId
    }), config.body = formData;
    try {
      const response = await fetch(`${window.Shopify.routes.root}cart/add`, config),
        data = await response.json();
      if (!response.ok || data.status) {
        console.error("Cart add failed:", data), this.cart?.hideLineItemSkeleton(), showPostAtcModal && postAtcModal.close(), data.message && alert(data.message);
        return
      }
      this.productInfo && this.resetQuantitySelector(), window.TcSizePreferences?.applyCartAddResponseSizes(data);
      const addedItem = Array.isArray(data?.items) ? data.items[0] : data;
      if (reportLiveAddToCart({
          pageHandle: this.productInfo?.dataset.liveStream,
          productId: addedItem?.product_id,
          variantId: addedItem?.variant_id,
          productTitle: addedItem?.product_title,
          variantTitle: addedItem?.variant_title
        }), this.cart) {
        const openCart = !isClearance && !showPostAtcModal;
        if (isClearance && document.dispatchEvent(new CustomEvent("clearanceatcsuccess", {
            bubbles: !0,
            detail: {
              productTitle: this.productInfo.dataset.productTitle || "",
              productId: addedItem?.product_id || this.productInfo.dataset.productId || null,
              variantId: addedItem?.variant_id || addedItem?.id || null,
              source: isClearancePageQuickAdd ? "clearance-v3-quick-add" : "product-form"
            }
          })), typeof data?.items == "object" || data.sections === null) {
          const addedVariantId = data?.items?.[0]?.variant_id || data?.items?.[0]?.id || null;
          document.dispatchEvent(new CustomEvent("cartaddsuccess", {
            detail: {
              openCart,
              variantId: addedVariantId
            }
          }))
        } else {
          const addedVariantId = data?.variant_id || data?.id || null;
          addedVariantId && (this.cart.dataset.scrollToVariantId = addedVariantId), CartPerformance.measure("add:paint-updated-sections", () => {
            this.cart.renderContents(data, openCart)
          })
        }
        this.cart.classList.remove("cart-drawer__adding-to-cart");
        const quickAddModal = document.querySelector("quick-modal");
        quickAddModal && this.productInfo.dataset.pageType !== "bundle builder" && quickAddModal.close();
        let cartSource;
        this.productInfo.dataset.pdpType === "popup" ? (cartSource = "Quick View", this.productInfo.dataset.pageType === "bundle builder" && (cartSource = "AMSM")) : cartSource = packSize === "Single" ? "PDP Singles" : "PDP Curated Pack", window.dataLayer = window.dataLayer || [], dataLayer.push({
          ecommerce: null
        }), window.dataLayer.push({
          event: "add_to_cart",
          cart_source: cartSource,
          membership_status: this.productInfo.dataset.membershipStatus,
          ...window.intelligemsMeta,
          userId: this.productInfo.dataset.customerId || null,
          page_type: this.productInfo.dataset.pageType,
          color_pack: this.productInfo.dataset.colorPack,
          login_status: this.productInfo.dataset.loginStatus,
          pack_quantity: this.productInfo.dataset.packQuantity,
          pdp_type: this.productInfo.dataset.pdpType,
          ecommerce: {
            currency: this.productInfo.dataset.ecommerceCurrency,
            value: Number(this.productInfo.dataset.productPrice),
            items: [{
              item_id: Number(this.productInfo.dataset.productId),
              item_name: this.productInfo.dataset.productTitle,
              coupon: "",
              discount: Number(this.productInfo.dataset.productDiscount),
              index: 1,
              cart_source: cartSource,
              item_brand: this.productInfo.dataset.productBrand,
              item_category: this.productInfo.dataset.productCategory,
              item_category2: this.productInfo.dataset.productCategory2,
              item_category3: Number(this.productInfo.dataset.productCategory3),
              item_category4: this.productInfo.dataset.productCategory4,
              item_category5: this.productInfo.dataset.productCategory5,
              item_list_id: "",
              item_list_name: "",
              item_variant: this.productInfo.dataset.colorPack,
              price: Number(this.productInfo.dataset.productPrice),
              quantity: packSize === "Single" || isClearance ? Number(quantity) : 1,
              style_number: this.productInfo.dataset.styleNumber ? this.productInfo.dataset.styleNumber : "",
              sku_id: this.productInfo.dataset.sku ? this.productInfo.dataset.sku : "",
              variant_id: this.productInfo.dataset.variantId ? this.productInfo.dataset.variantId : ""
            }]
          }
        })
      }
    } catch (e) {
      console.error(e), postAtcModal?.close()
    } finally {
      this.submitButton.classList.remove("loading"), this.submitButton.removeAttribute("aria-busy"), this.cart && this.cart.classList.contains("is-empty") && this.cart.classList.remove("is-empty"), this.error || this.submitButton.removeAttribute("aria-disabled"), this.submitSpinner?.classList.add("hidden"), this.isSubmitting = !1, document.dispatchEvent(new CustomEvent("cartupdatesuccess"))
    }
  }
  getBundleSelections() {
    return this.productInfo ? (Array.isArray(this.productInfo.bundleSelections) || (this.productInfo.bundleSelections = []), this.productInfo.bundleSelections) : []
  }
  renderBundleBuilderState() {
    if (!this.bundleBuilder || !this.productInfo) return;
    const isBundleMode = this.productInfo.dataset.bundleMode === "true";
    if (this.bundleBuilder.hidden = !isBundleMode, !isBundleMode) return;
    const bundleSelections = this.getBundleSelections(),
      bundleLimit = Number(this.productInfo.dataset.bundleMaxItems || 6),
      remaining = Math.max(bundleLimit - bundleSelections.length, 0);
    this.bundleBuilderStatus && (this.bundleBuilderStatus.textContent = remaining ? `Add ${remaining} more product${remaining===1?"":"s"} to complete your bundle` : "Bundle complete. Add it to cart when ready."), this.bundleBuilderSlots.forEach((slot, index) => {
      const selection = bundleSelections[index],
        slotText = slot.querySelector(".liquid-pdp__bundle-builder-slot-text");
      slot.classList.toggle("is-filled", !!selection), slot.style.backgroundImage = "", slotText && (slotText.textContent = selection ? selection.color : "Pick a variant")
    })
  }
  async handleBundleSubmit() {
    if (!this.productInfo) return;
    const bundleSelections = this.getBundleSelections();
    if (!this.productInfo.isBundleReady?.()) return;
    const bundleInfo = _h7(Object.entries(bundleSelections.reduce((acc, item) => {
        const key = item.id;
        return acc[key] = (acc[key] || 0) + 1, acc
      }, {})).map(([id, quantity]) => `${id}b${quantity}`).join("g")),
      bundleVariantId = Number(this.productInfo.dataset.bundleProductVariantId);
    if (!bundleVariantId) throw new Error(`product-form.handleBundleSubmit: missing data-bundle-product-variant-id on product-info (handle=${this.productInfo.dataset.bundleProductHandle||"unknown"})`);
    const items = [{
        id: bundleVariantId,
        quantity: 1,
        properties: {
          _bundleInfo: bundleInfo,
          ...this.productInfo.dataset.liveStream ? {
            _live_stream: this.productInfo.dataset.liveStream
          } : {}
        }
      }],
      insiderClubUpsell = this.productInfo.querySelector('input[name="insider-club-upsell"]');
    if (insiderClubUpsell?.checked) {
      const insiderItem = {
        id: Number(insiderClubUpsell.value),
        quantity: 1
      };
      insiderClubUpsell.dataset.sellingPlan && (insiderItem.selling_plan = Number(insiderClubUpsell.dataset.sellingPlan)), items.push(insiderItem)
    }
    const familySingles = this.productInfo.jsonData?.singles_data_json,
      familyHandles = Array.isArray(familySingles) ? familySingles.map(p => p.handle) : [],
      hasForeignSingle = bundleSelections.some(s => s?.handle && familyHandles.length && !familyHandles.includes(s.handle)),
      countMismatch = bundleSelections.length !== this.productInfo.bundleLimit;
    (hasForeignSingle || countMismatch) && console.warn(`[custom-pack ATC] MISMATCH \u2014 parent ${this.productInfo.dataset.bundleProductHandle||"unknown"} vs ${bundleSelections.length} singles`), this.isSubmitting = !0, this.submitButton.setAttribute("aria-disabled", !0), this.submitButton.setAttribute("aria-busy", "true"), this.submitButton.classList.add("loading"), this.submitSpinner?.classList.remove("hidden");
    const postAtcModal = this.getEligiblePostAtcModal();
    postAtcModal && postAtcModal.open({
      title: this.productInfo.dataset.productTitle,
      size: this.productInfo.dataset.selectedSize,
      priceFormatted: this.productInfo.dataset.productPriceFormatted,
      image: this.productInfo.querySelector(".liquid-pdp__gallery-main img")?.src || "",
      productId: this.productInfo.dataset.productId
    });
    try {
      const response = await fetch(`${window.Shopify.routes.root}cart/add.js`, {
          method: "POST",
          headers: {
            "Content-Type": "application/json"
          },
          body: JSON.stringify({
            items
          })
        }),
        data = await response.json();
      if (!response.ok || data.status) {
        console.error("Bundle add failed:", data), postAtcModal?.close(), data.message && alert(data.message);
        return
      }
      window.TcSizePreferences?.applyCartAddResponseSizes(data), window.TcSizePreferences?.applyBundleSelectionSizes(bundleSelections);
      const addedBundleItem = Array.isArray(data?.items) ? data.items[0] : data;
      reportLiveAddToCart({
        pageHandle: this.productInfo?.dataset.liveStream,
        productId: addedBundleItem?.product_id,
        variantId: addedBundleItem?.variant_id,
        productTitle: addedBundleItem?.product_title,
        variantTitle: addedBundleItem?.variant_title
      }), this.renderBundleBuilderState(), this.productInfo.updateBundleModeUi(), document.dispatchEvent(new CustomEvent("cartaddsuccess", {
        detail: {
          openCart: !postAtcModal,
          refreshCart: !0,
          variantId: bundleVariantId
        }
      }))
    } catch (e) {
      console.error(e)
    } finally {
      this.submitButton.classList.remove("loading"), this.submitButton.removeAttribute("aria-busy"), this.submitButton.removeAttribute("aria-disabled"), this.submitSpinner?.classList.add("hidden"), this.isSubmitting = !1, document.dispatchEvent(new CustomEvent("cartupdatesuccess"))
    }
  }
}