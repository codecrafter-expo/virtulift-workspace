// source: https://www.trueclassictees.com/cdn/shop/t/645/assets/liquid-pdp.js?v=93288914042350078911791248801
const logPDP = !0;

function getPdpTranslations() {
  const el = document.querySelector(".js-pdp-translations");
  if (!el) return {};
  try {
    return JSON.parse(el.textContent)
  } catch {
    return {}
  }
}

function getPdpTranslation(key, fallback = "") {
  const value = getPdpTranslations()?.[key];
  return typeof value == "string" && value.length > 0 ? value : fallback
}

function escapePdpHtml(value) {
  return `${value||""}`.replace(/[&<>"']/g, char => ({
    "&": "&amp;",
    "<": "&lt;",
    ">": "&gt;",
    '"': "&quot;",
    "'": "&#39;"
  })[char])
}

function isClearanceTagModeSafe() {
  return typeof isClearanceTagMode == "function" ? isClearanceTagMode() : !1
}

function getClearanceProgressDiscountTiers() {
  return getClearanceDiscountTierList().map(function(tier) {
    return {
      quantity: tier.quantity,
      discount_percentage: tier.percentage
    }
  })
}

function updateClearanceProgressBar(root = document) {
  const productInfo = root.matches?.("product-info") ? root : root.querySelector?.("product-info");
  if (!productInfo) return;
  const banner = productInfo.querySelector(".js-menu-with-pdp-clearance-progress");
  if (!banner) return;
  const discountTiers = getClearanceProgressDiscountTiers(),
    clearanceCount = Number(banner.dataset.clearanceCount || 0),
    bannerText = banner.querySelector(".menu-with-pdp__inline-clearance-progress__text"),
    progressBar = banner.querySelector(".menu-with-pdp__inline-clearance-progress__progress-bar-inner");
  if (!bannerText || !progressBar || discountTiers.length === 0) return;
  const progressBarWrapper = banner.querySelector(".menu-with-pdp__inline-clearance-progress__progress-bar");
  if (isClearanceTagModeSafe()) {
    bannerText.innerHTML = `<span>${window.TC_CLEARANCE_CONFIG?.savingsMessageHtml||""}</span>`, progressBarWrapper && (progressBarWrapper.hidden = !0);
    return
  }
  progressBarWrapper && (progressBarWrapper.hidden = !1);
  const lastDiscountTier = discountTiers[discountTiers.length - 1],
    t = getPdpTranslations();
  if (clearanceCount >= lastDiscountTier.quantity) bannerText.innerHTML = `<span>${(t.clearance_unlocked_html||"Clearance: <strong>Extra __PCT__% OFF unlocked!</strong>").replace("__PCT__",lastDiscountTier.discount_percentage)}</span>`;
  else {
    const nextTier = discountTiers.find(tier => clearanceCount < tier.quantity);
    if (nextTier) {
      const count = nextTier.quantity - clearanceCount,
        template = clearanceCount === 0 ? t.clearance_add_more_html || "Clearance: Add __COUNT__ to get an <strong>Extra __PCT__% OFF</strong>" : t.clearance_add_more_with_more_html || "Clearance: Add __COUNT__ more to get an <strong>Extra __PCT__% OFF</strong>";
      bannerText.innerHTML = `<span>${template.replace("__COUNT__",count).replace("__PCT__",nextTier.discount_percentage)}</span>`
    }
  }
  const percentageForEachTier = 100 / discountTiers.length;
  let progressBarPercentage = 0;
  discountTiers.forEach((tier, index) => {
    if (clearanceCount >= tier.quantity) {
      progressBarPercentage += percentageForEachTier;
      return
    }
    if (index === 0) {
      progressBarPercentage += percentageForEachTier * clearanceCount / tier.quantity;
      return
    }
    const previousTier = discountTiers[index - 1];
    clearanceCount > previousTier.quantity && (progressBarPercentage += percentageForEachTier * (clearanceCount - previousTier.quantity) / (tier.quantity - previousTier.quantity))
  }), progressBar.style.setProperty("--percentage", `${Math.min(progressBarPercentage,100)}%`)
}
async function refreshClearanceProgressBarCount(root = document) {
  const productInfo = root.matches?.("product-info") ? root : root.querySelector?.("product-info");
  if (!productInfo) return;
  const banner = productInfo.querySelector(".js-menu-with-pdp-clearance-progress");
  if (banner) {
    if (isClearanceTagModeSafe()) return updateClearanceProgressBar(productInfo);
    try {
      const cart = await (await fetch(`${window.Shopify.routes.root}cart.js`)).json(),
        clearanceCount = Array.isArray(cart.items) ? cart.items.reduce((total, item) => item.properties?._clearance === "true" ? total + item.quantity : total, 0) : 0;
      banner.dataset.clearanceCount = String(clearanceCount), updateClearanceProgressBar(productInfo)
    } catch (error) {
      console.error("Failed to refresh clearance count:", error)
    }
  }
}
if (!customElements.get("product-style")) {
  class ProductStyles extends HTMLElement {
    constructor() {
      super()
    }
    connectedCallback() {
      this.productInfo = this.closest("product-info"), this.addEventListener("change", event => {
        const target = event.target;
        (this.productInfo?.dataset.showOnlyClearance === "true" ? !!target.dataset.clearanceProductUrl?.trim() : target.classList.contains("js-is-clearance")) ? this.productInfo.dataset.productClearance = "true": this.productInfo.dataset.productClearance = "false", this.productInfo?.syncPdpQuantitySelector();
        const label = target.parentNode;
        label && (label.classList.add("loading"), label.querySelector(".loading__spinner")?.classList.remove("hidden")), publish(PUB_SUB_EVENTS.onStyleChange, {
          data: {
            event,
            target,
            label
          }
        })
      }), this.initCompareModalButtons()
    }
    initCompareModalButtons() {
      this.querySelectorAll(".js-open-modal").forEach(button => {
        button.addEventListener("click", () => {
          const modalTrigger = button.querySelector("general-modal .js-modal-trigger");
          modalTrigger && modalTrigger.click()
        })
      })
    }
  }
  customElements.define("product-style", ProductStyles)
}
if (!customElements.get("product-pack-selector")) {
  class ProductPackSelector extends HTMLElement {
    constructor() {
      super()
    }
    connectedCallback() {
      this.productInfo = this.closest("product-info"), this.addEventListener("change", event => {
        const target = event.target;
        (this.productInfo?.dataset.showOnlyClearance === "true" ? !!target.dataset.clearanceProductUrl?.trim() : target.classList.contains("js-is-clearance")) ? this.productInfo.dataset.productClearance = "true": this.productInfo.dataset.productClearance = "false", this.productInfo?.syncPdpQuantitySelector(null, target.dataset.size);
        const label = target.parentNode;
        label && (label.classList.add("loading"), label.querySelector(".loading__spinner")?.classList.remove("hidden")), publish(PUB_SUB_EVENTS.onPackSizeChange, {
          data: {
            event,
            target
          }
        })
      })
    }
  }
  customElements.define("product-pack-selector", ProductPackSelector)
}
if (!customElements.get("manual-discount-code")) {
  class ManualDiscountCode extends HTMLElement {
    connectedCallback() {
      this.button = this.querySelector(".pdp-discount-code__button"), this.status = this.querySelector(".pdp-discount-code__status"), this.discountCode = this.dataset.discountCode, this.discountPercentage = Number(this.dataset.discountPercentage || 0), this.isApplied = this.dataset.applied === "true", this.isAppliedFromLiquid = this.isApplied, this.applyLabel = this.dataset.applyLabel || "", this.appliedLabel = this.dataset.appliedLabel || "", this.errorMessage = this.dataset.errorMessage || "", !(!this.button || !this.discountCode) && (this.isApplied ? this.persistAppliedState() : this.getPersistedAppliedState() && (this.isApplied = !0, this.dataset.applied = "true"), this.updateState(), this.isApplied && this.applyManualDiscountPriceUi(), this.reconcileAppliedState(), this.button.addEventListener("click", this.handleApplyDiscount, {
        capture: !0
      }))
    }
    disconnectedCallback() {
      this.button?.removeEventListener("click", this.handleApplyDiscount, {
        capture: !0
      })
    }
    handleApplyDiscount = async event => {
      if (event?.preventDefault?.(), event?.stopPropagation?.(), event?.stopImmediatePropagation?.(), this.isApplied || !this.discountCode) return;
      this.button.disabled = !0, this.button.classList.add("is-loading"), this.button.setAttribute("aria-busy", "true"), navigator.clipboard?.writeText && navigator.clipboard.writeText(this.discountCode).catch(() => {});
      const MAX_ATTEMPTS = 3;
      let lastError;
      for (let attempt = 1; attempt <= MAX_ATTEMPTS; attempt++) try {
        const response = await fetch(`${window.Shopify.routes.root}discount/${encodeURIComponent(this.discountCode)}`, {
          method: "GET",
          credentials: "same-origin",
          headers: {
            "Content-Type": "application/json"
          }
        });
        if (!response.ok) throw new Error(`Discount request failed with status ${response.status}`);
        this.markAsApplied(), document.dispatchEvent(new CustomEvent("cartaddsuccess", {
          detail: {
            openCart: !1,
            refreshCart: !0
          }
        }));
        break
      } catch (error) {
        if (lastError = error, attempt < MAX_ATTEMPTS) {
          await new Promise(resolve => window.setTimeout(resolve, 1e3));
          continue
        }
        console.error("[manual-discount-code]", lastError), this.button.disabled = !1, this.button.classList.remove("is-loading"), this.button.removeAttribute("aria-busy")
      }
    };
    markAsApplied() {
      this.isApplied = !0, this.dataset.applied = "true", this.persistAppliedState(), this.updateState(), this.applyManualDiscountPriceUi(), requestAnimationFrame(() => this.applyManualDiscountPriceUi()), window.setTimeout(() => this.applyManualDiscountPriceUi(), 250)
    }
    updateState() {
      this.button && (this.button.classList.remove("is-loading"), this.button.removeAttribute("aria-busy"), this.isApplied ? (this.button.disabled = !0, this.setButtonLabel(this.appliedLabel), this.button.classList.add("pdp-discount-code__button--applied"), this.clearStatus()) : (this.button.disabled = !1, this.setButtonLabel(this.applyLabel), this.button.classList.remove("pdp-discount-code__button--applied")))
    }
    setButtonLabel(label) {
      const buttonText = this.button.querySelector(".js-discount-code-button-text");
      buttonText ? buttonText.textContent = label : this.button.textContent = label
    }
    setStatus(message, isError) {
      this.status && (this.status.hidden = !1, this.status.classList.remove("visually-hidden"), this.status.classList.toggle("is-error", isError), this.status.textContent = message)
    }
    clearStatus() {
      this.status && (this.status.hidden = !0, this.status.classList.add("visually-hidden"), this.status.classList.remove("is-error"), this.status.textContent = "")
    }
    async reconcileAppliedState() {
      if (this.discountCode) try {
        const response = await fetch(`${window.Shopify.routes.root}cart.js`, {
          method: "GET",
          credentials: "same-origin",
          headers: {
            Accept: "application/json"
          }
        });
        if (!response.ok) return;
        const cart = await response.json(),
          itemCount = Number(cart?.item_count || 0),
          discountApplications = Array.isArray(cart?.cart_level_discount_applications) ? cart.cart_level_discount_applications : [],
          normalizedDiscountCode = this.discountCode.trim().toLowerCase();
        if (discountApplications.some(discountApplication => `${discountApplication?.title||""}`.split(":")[0].trim().toLowerCase() === normalizedDiscountCode)) {
          this.isApplied || (this.isApplied = !0, this.dataset.applied = "true", this.updateState()), this.persistAppliedState(), this.applyManualDiscountPriceUi();
          return
        }
        if (itemCount > 0 && !this.isAppliedFromLiquid && this.getPersistedAppliedState()) {
          this.clearPersistedAppliedState(), this.isApplied && (this.isApplied = !1, this.dataset.applied = "false", this.updateState());
          return
        }
        itemCount === 0 && !this.isAppliedFromLiquid && this.getPersistedAppliedState() && this.applyManualDiscountPriceUi()
      } catch (error) {
        console.warn("[manual-discount-code] Failed to reconcile applied state", error)
      }
    }
    applyManualDiscountPriceUi() {
      this.isApplied && (this.closest("product-info")?.applyManualDiscountPriceUi?.(this.discountPercentage), this.dispatchEvent(new CustomEvent("manual-discount-code:applied", {
        bubbles: !0,
        detail: {
          discountPercentage: this.discountPercentage
        }
      })))
    }
    get storageKey() {
      return `manual-discount-code:${this.discountCode?.trim()?.toUpperCase?.()||""}`
    }
    persistAppliedState() {
      try {
        window.localStorage?.setItem(this.storageKey, "true")
      } catch (error) {
        console.warn("[manual-discount-code] Failed to persist applied state", error)
      }
    }
    getPersistedAppliedState() {
      try {
        return window.localStorage?.getItem(this.storageKey) === "true"
      } catch (error) {
        return console.warn("[manual-discount-code] Failed to read applied state", error), !1
      }
    }
    clearPersistedAppliedState() {
      try {
        window.localStorage?.removeItem(this.storageKey)
      } catch (error) {
        console.warn("[manual-discount-code] Failed to clear applied state", error)
      }
    }
  }
  customElements.define("manual-discount-code", ManualDiscountCode)
}
if (!customElements.get("product-info")) {
  class ProductInfo extends HTMLElement {
    onVariantChangeUnsubscriber = void 0;
    onStyleChangeUnsubscriber = void 0;
    onPackColorsChangeUnsubscriber = void 0;
    onPackChangeUnsubscriber = void 0;
    onTypeChangeUnsubscriber = void 0;
    abortController = null;
    responseCache = new Map;
    preProcessHtmlCallbacks = [];
    postProcessHtmlCallbacks = [];
    allOptionsSelected = !1;
    firstLoadLimit = 9;
    firstLoadLimitClearance = 6;
    handleManualDiscountApplied = event => {
      const discountPercentage = Number(event.detail?.discountPercentage || 0);
      discountPercentage > 0 && this.applyManualDiscountPriceUi(discountPercentage)
    };
    handleClearanceQuantityChange = event => {
      event.target?.matches("[data-clearance-quantity-input]") && this.updateSelectedClearanceFinalPrice()
    };
    constructor() {
      super()
    }
    connectedCallback() {
      if (updateClearanceProgressBar(this), this.addEventListener("manual-discount-code:applied", this.handleManualDiscountApplied), this.addEventListener("change", this.handleClearanceQuantityChange), this.onVariantChangeUnsubscriber = subscribe(PUB_SUB_EVENTS.optionValueSelectionChange, this.handleOptionValueChange.bind(this)), this.onStyleChangeUnsubscriber = subscribe(PUB_SUB_EVENTS.onStyleChange, this.handleStyleChange.bind(this)), this.onPackColorsChangeUnsubscriber = subscribe(PUB_SUB_EVENTS.onPackColorsChange, this.handleProductChange.bind(this)), this.onPackChangeUnsubscriber = subscribe(PUB_SUB_EVENTS.onPackSizeChange, this.handlePackSizeChange.bind(this)), this.onTypeChangeUnsubscriber = subscribe(PUB_SUB_EVENTS.onTypeChange, this.handleTypeChange.bind(this)), this.symbol = this.dataset.currencySymbol, this.syncPdpQuantitySelector(), !this.dataset.liveStream) {
        const liveStreamParam = new URLSearchParams(window.location.search).get("live_stream");
        liveStreamParam && (this.dataset.liveStream = liveStreamParam)
      }
      this.metafieldSizes = window.TcSizePreferences.parseMetafieldSizes(this.dataset.metafieldSizes), this.restoreSizePreference(), this.dataset.pdpType === "page" && this.dataset.galleryLayout === "grid" && (this.header = document.querySelector(".main-nav__wrapper"), this.announcementBar = document.querySelector(".new-announcement-bar__wrapper"), this.pdpUi = this.querySelector(".liquid-pdp__ui"), this.header && this.announcementBar && this.pdpUi && window.addEventListener("scroll", this.stickyProductInfo.bind(this), {
        passive: !0
      })), document.querySelector('input[name="insider-club-upsell"]')?.checked ? document.querySelector("product-form shopify-accelerated-checkout")?.classList.add("hidden") : document.querySelector("product-form shopify-accelerated-checkout")?.classList.remove("hidden"), this.setupPayLaterModal(), this.setupCustomPackButtonDelegation(), this.setupUpgradeBarDelegation(), this.setupInsiderUpsellDelegation(), this.dataset.productId && RecentlyViewed && RecentlyViewed.addProduct(this.dataset.productId, this.dataset.productCategory5), this.packProgress && requestAnimationFrame(() => this.applyPackProgressBoost()), requestAnimationFrame(() => this.syncManualDiscountPriceUi()), this.isCustomPackEligible() && this.initializeBundleState()
    }
    setupCustomPackButtonDelegation() {
      this.addEventListener("click", event => {
        if (!this.isCustomPackEligible()) return;
        const tcpEditTrigger = event.target.closest("[data-tcp-edit]");
        if (tcpEditTrigger) {
          if (event.preventDefault(), this.querySelector("product-form")?.classList.contains("loading")) return;
          const packColorsRaw = tcpEditTrigger.closest(".liquid-pdp__product-colors-button-wrapper")?.querySelector("input[data-color-list]")?.dataset.colorList || "";
          this.revealTCustomPack(packColorsRaw);
          return
        }
        event.target.closest("[data-tcp-byo]") && (event.preventDefault(), this.revealTCustomPackEmpty())
      })
    }
    setupUpgradeBarDelegation() {
      this.addEventListener("click", event => {
        const bar = event.target.closest("[data-upgrade-bar]");
        if (!bar || !this.contains(bar)) return;
        event.preventDefault();
        const targetSize = bar.dataset.upgradePackSize;
        if (!targetSize) return;
        const radio = this.querySelector(`product-pack-selector input[type="radio"][data-size="${targetSize}"]`);
        radio && (radio.checked = !0, radio.dispatchEvent(new Event("change", {
          bubbles: !0
        })))
      })
    }
    setupInsiderUpsellDelegation() {
      this.addEventListener("click", event => {
        const insiderWrapper = event.target.closest(".liquid-pdp__insider-wrapper.js-insider-club-upsell");
        if (!insiderWrapper || !this.contains(insiderWrapper)) return;
        const insider = insiderWrapper.querySelector(".liquid-pdp__insider");
        !insider || !insider.classList.contains("active") || (event.preventDefault(), this.openMiniCart())
      })
    }
    openMiniCart() {
      const cartDrawer = document.querySelector("cart-drawer");
      if (cartDrawer && typeof cartDrawer.open == "function") {
        cartDrawer.open();
        return
      }
      const miniCartTrigger = document.querySelector("#mini-cart-open");
      miniCartTrigger && miniCartTrigger.click()
    }
    disconnectedCallback() {
      this.removeEventListener("manual-discount-code:applied", this.handleManualDiscountApplied), this.removeEventListener("change", this.handleClearanceQuantityChange), this.dataset.pdpType === "page" && window.removeEventListener("scroll", this.stickyProductInfo.bind(this))
    }
    stickyProductInfo() {
      this.stickyTop = this.header.clientHeight + this.announcementBar.clientHeight, this.style.setProperty("--pdp-info-sticky-top", `${this.stickyTop}px`), window.innerWidth >= 1200 && this.dataset.galleryLayout === "grid" ? this.classList.add("is-sticky") : this.classList.remove("is-sticky")
    }
    handleOptionValueChange({
      data: {
        event,
        target,
        selectedOptionValues
      }
    }) {
      if (!this.contains(event.target)) return;
      const optionGroup = target.closest(".liquid-pdp__variant-selector-buttons");
      if (optionGroup) {
        const header = optionGroup.previousElementSibling;
        if (header) {
          const sizeDisplay = header.querySelector(".js-selected-size-display");
          if (sizeDisplay) {
            const t = getPdpTranslations();
            target.value === "XS" || target.value === "XSM" ? sizeDisplay.textContent = t.size_x_small || "X-Small" : target.value === "S" || target.value === "SM" ? sizeDisplay.textContent = t.size_small || "Small" : target.value === "M" || target.value === "MD" ? sizeDisplay.textContent = t.size_medium || "Medium" : target.value === "L" || target.value === "LG" ? sizeDisplay.textContent = t.size_large || "Large" : target.value === "XL" || target.value === "XLG" ? sizeDisplay.textContent = t.size_x_large || "X-Large" : target.value === "2XL" || target.value === "2XLG" ? sizeDisplay.textContent = t.size_2x_large || "2X-Large" : target.value === "3XL" || target.value === "3XLG" ? sizeDisplay.textContent = t.size_3x_large || "3X-Large" : target.value === "4XL" || target.value === "4XLG" ? sizeDisplay.textContent = t.size_4x_large || "4X-Large" : sizeDisplay.textContent = target.value
          }
        }
      }
      if (this.isCustomPackEligible() && this.isBundleMode) {
        const main = this.getMainVariantSelects();
        if (main) {
          const selectedInputs = Array.from(main.querySelectorAll("input:checked")).map(i => i.value);
          this.dataset.selectedSize = selectedInputs.join(" / ")
        }
        const tcp = this.querySelector("t-custom-pack");
        tcp && typeof tcp.applyMainSizeToAllSlots == "function" && tcp.applyMainSizeToAllSlots(this.dataset.selectedSize);
        const refProduct = this.jsonData?.packs_data_json?.[0] || this.jsonData?.singles_data_json?.[0];
        refProduct && this.updateProductAvailableState(refProduct), document.dispatchEvent(new Event("sizeChanged"));
        return
      }
      if (this._oosOriginalContext) {
        const optionGroups = this.querySelector("variant-selects")?.querySelectorAll(".liquid-pdp__variant-selector-buttons"),
          selectedInputs = Array.from(optionGroups || []).map(g => g.querySelector("input:checked")).filter(i => i !== null).map(i => i.value);
        if (selectedInputs.length === (optionGroups?.length || 0)) {
          const selectedTitle = selectedInputs.join(" / ");
          this.dataset.selectedSize = selectedTitle;
          const origVariant = this._oosOriginalContext.variants.find(v => v.title === selectedTitle);
          if (origVariant)
            if (origVariant.oos_substitute) {
              const sub = origVariant.oos_substitute,
                checkedProductId = Number(this.querySelector("product-colors input:checked")?.dataset.productId),
                checkedProduct2 = this.getProductById(checkedProductId);
              checkedProduct2 && this.updateProductAvailableState(checkedProduct2);
              const productUrl = `${Shopify.routes.root}products/${sub.product_handle}`;
              this._isOosSubstituteSwap = !0;
              const updateCallback = this.handleDataUpdateBig(productUrl);
              this.renderProductInfo({
                requestUrl: this.buildRequestUrlWithParams(productUrl, [], !1, sub.variant_id),
                callback: html => {
                  updateCallback(html), this._isOosSubstituteSwap = !1, this.showOosSubstituteBubble(sub.text)
                }
              });
              return
            } else {
              const origHandle = this._oosOriginalContext.productHandle,
                wasExpanded = this.querySelector(".liquid-pdp__product-colors-buttons")?.classList.contains("colors-buttons-expanded");
              this._oosOriginalContext = null, this.hideOosSubstituteBubble();
              const productUrl = `${Shopify.routes.root}products/${origHandle}`,
                updateCallback = this.handleDataUpdateBig(productUrl);
              this.renderProductInfo({
                requestUrl: this.buildRequestUrlWithParams(productUrl, [], !1, origVariant.id),
                callback: html => {
                  if (updateCallback(html), wasExpanded) {
                    const buttons = this.querySelector(".liquid-pdp__product-colors-buttons");
                    buttons && buttons.classList.add("colors-buttons-expanded")
                  }
                }
              });
              return
            }
        }
      }
      const checkedProduct = this.querySelector("product-colors input:checked");
      if (!checkedProduct) return;
      const productId = Number(checkedProduct.dataset.productId);
      let productFound = this.jsonData.packs_data_json.find(product => product.id === productId);
      if (productFound || (productFound = this.jsonData.singles_data_json.find(product => product.id === productId)), this.dataset.noPdpAppData === "true") {
        const productUrl = this.dataset.url;
        this.renderProductInfo({
          requestUrl: this.buildRequestUrlWithParams(productUrl, selectedOptionValues, !1, null),
          callback: this.handleDataUpdateBig(productUrl)
        })
      } else if (this.updateFormState(productFound), this.syncShopPayButtonState(), this.updateProductGalleryPosition(productFound), this.dataset.isVarietyPacks === "true") return;
      if (this.isCustomPackEligible()) {
        const tcp = this.querySelector("t-custom-pack");
        tcp && typeof tcp.applyMainSizeToAllSlots == "function" && tcp.applyMainSizeToAllSlots(this.dataset.selectedSize)
      }
      document.dispatchEvent(new Event("sizeChanged"))
    }
    getSizePreferenceKey(optionName) {
      return window.TcSizePreferences.getOptionSizeKey(optionName)
    }
    findRadioForSizeValue(optionGroup, key, value) {
      const {
        normalizeSize,
        getTopSizeAliases
      } = window.TcSizePreferences, inputs = Array.from(optionGroup.querySelectorAll('input[type="radio"]'));
      if (key === "bottomWaist") {
        const normWaist = normalizeSize(value);
        return inputs.find(input => {
          const v = normalizeSize(input.value);
          return v === normWaist || v === `W${normWaist}`
        }) || null
      }
      if (key === "bottomLength") {
        const normLength = normalizeSize(value),
          lengthNum = normLength.replace(/L$/, "");
        return inputs.find(input => {
          const v = normalizeSize(input.value);
          return v === normLength || v === lengthNum || v === `${lengthNum}L`
        }) || null
      }
      const aliases = getTopSizeAliases(value);
      return inputs.find(input => aliases.includes(normalizeSize(input.value))) || null
    }
    findMatchingInputForKey(optionGroups, key, value) {
      if (!value) return null;
      const group = optionGroups.find(g => this.getSizePreferenceKey(g.dataset.optionName) === key);
      return group ? this.findRadioForSizeValue(group, key, value) : null
    }
    selectSizeInputs(inputs) {
      const selectedInputs = new Set(inputs),
        optionGroups = new Set(inputs.map(input => input.closest(".liquid-pdp__variant-selector-buttons")).filter(Boolean));
      for (const optionGroup of optionGroups) {
        const groupInputs = optionGroup.querySelectorAll('input[type="radio"]');
        for (const input of groupInputs) {
          const isSelected = selectedInputs.has(input);
          input.checked = isSelected, input.toggleAttribute("checked", isSelected)
        }
      }
      const lastInput = inputs[inputs.length - 1];
      customElements.whenDefined("variant-selects").then(function() {
        lastInput.dispatchEvent(new Event("change", {
          bubbles: !0
        }))
      })
    }
    arePreferredSizeInputsAvailable(optionGroups, inputs) {
      if (inputs.some(input => input.getAttribute("aria-disabled") === "true" || input.classList.contains("disabled"))) return !1;
      const jsonData = this.jsonData;
      if (!jsonData) return !0;
      const productFound = [jsonData.packs_data_json, jsonData.singles_data_json, jsonData.families_data_json, jsonData.alternative_length_family_data_json].filter(Array.isArray).flat().find(product => product.id === Number(this.dataset.productId));
      if (!Array.isArray(productFound?.variants)) return !0;
      const preferredOptions = inputs.map(input => ({
        index: optionGroups.indexOf(input.closest(".liquid-pdp__variant-selector-buttons")),
        value: window.TcSizePreferences.normalizeSize(input.value)
      })).filter(option => option.index >= 0);
      if (!preferredOptions.length) return !0;
      const matchingVariants = productFound.variants.filter(variant => preferredOptions.every(option => window.TcSizePreferences.normalizeSize(variant.options?.[option.index]) === option.value));
      return matchingVariants.length ? matchingVariants.some(variant => variant.available) : !0
    }
    restoreSizePreference() {
      if (this.dataset.selectedSize) return;
      const variantSelects = this.querySelector("variant-selects");
      if (!variantSelects) return;
      const optionGroups = Array.from(variantSelects.querySelectorAll(".liquid-pdp__variant-selector-buttons"));
      if (!optionGroups.length || optionGroups.some(group => group.querySelector("input:checked"))) return;
      const sizes = window.TcSizePreferences.getEffectiveSizes(this.metafieldSizes);
      if (!sizes) return;
      const topInput = this.findMatchingInputForKey(optionGroups, "top", sizes.top);
      if (topInput && this.arePreferredSizeInputsAvailable(optionGroups, [topInput])) {
        this.selectSizeInputs([topInput]);
        return
      }
      const waistInput = this.findMatchingInputForKey(optionGroups, "bottomWaist", sizes.bottomWaist);
      if (!waistInput) return;
      const lengthInput = this.findMatchingInputForKey(optionGroups, "bottomLength", sizes.bottomLength),
        bottomInputs = lengthInput ? [waistInput, lengthInput] : [waistInput];
      this.arePreferredSizeInputsAvailable(optionGroups, bottomInputs) && this.selectSizeInputs(bottomInputs)
    }
    pushSizesToKlaviyo(sizes) {
      try {
        window.klaviyo = window.klaviyo || [], klaviyo.identify({
          "Preferred Top Size": sizes.top || "",
          "Preferred Bottom Waist": sizes.bottomWaist || "",
          "Preferred Bottom Length": sizes.bottomLength || ""
        })
      } catch (error) {
        console.warn("Unable to push sizes to Klaviyo", error)
      }
    }
    handleStyleChange({
      data: {
        event,
        target,
        label
      }
    }) {
      if (!this.contains(event.target)) return;
      this._oosOriginalContext = null, this.hideOosSubstituteBubble(), this.exitBundleMode();
      const isClearanceMode = this.dataset.showOnlyClearance === "true",
        clearanceProductUrl = target.dataset.clearanceProductUrl?.trim(),
        productUrl = isClearanceMode && clearanceProductUrl ? clearanceProductUrl : target.value,
        productFound = this.getProductByHandle(productUrl),
        fallbackProductId = Number(target.dataset.productId),
        productId = productFound?.id || fallbackProductId,
        variantId = Number.isFinite(productId) ? this.keepSize(productId) : null;
      this.dataset.optionsPoc === "true" && target.name === "product-style-alternative_length_family" ? this.renderOptionsPocLength(productUrl, variantId, label) : this.renderProductInfo({
        requestUrl: this.buildRequestUrlWithParams(productUrl, [], !1, variantId),
        callback: this.handleDataUpdateBig(productUrl, "style", label, target)
      });
      const styleOption = target.name.split("-")[1],
        styleValue = label.dataset.value;
      document.querySelector(".breadcrumbs__button__child-category") && (document.querySelector(".breadcrumbs__button__child-category").innerHTML = styleValue), document.dispatchEvent(new CustomEvent("product-style-updated", {
        detail: {
          styleOption,
          styleValue
        }
      }))
    }
    renderOptionsPocLength(productUrl, variantId, label) {
      const productForm = this.querySelector("product-form");
      productForm?.classList.add("loading"), this.renderProductInfo({
        requestUrl: this.buildRequestUrlWithParams(productUrl, [], !1, variantId),
        callback: html => {
          const variant = this.getSelectedVariant(html);
          this.updateOptionsPocProductState(html), this.updateURL(productUrl, variant?.id), this.updateOptionsPocSources(html), this.updateOptionsPocFormState(html, variant?.id), this.updateSizeChartModal(html), this.updateProductGalleryFromHtml(html), this.sendDataLayerInfo(), productForm?.classList.remove("loading"), label?.classList.remove("loading"), label?.querySelector(".loading__spinner")?.classList.add("hidden"), document.dispatchEvent(new CustomEvent("pdp-options:length-updated", {
            detail: {
              productUrl,
              variantId: variant?.id || null
            }
          }))
        }
      })
    }
    updateOptionsPocProductState(html) {
      const productInfo = html.querySelector("product-info");
      if (!productInfo) return;
      const productStateKeys = ["productAvailable", "productPackSize", "membershipStatus", "customerId", "colorPack", "loginStatus", "packQuantity", "ecommerceCurrency", "productPrice", "productPriceFormatted", "productCompareAtPrice", "productCompareAtPriceFormatted", "productId", "url", "productHandle", "productTitle", "productDiscount", "productBrand", "productCategory", "productCategory2", "productCategory3", "productCategory5", "sku", "lowStockVariant", "variantId", "selectedSize", "sizeGroup", "isWeeklyDeal", "weeklyDealDiscountPercentage", "productClearance", "productFinalSale", "pdpDiscountExcluded", "manualDiscountPercentage"];
      for (const key of productStateKeys) {
        const value = productInfo.dataset[key];
        value === void 0 ? delete this.dataset[key] : this.dataset[key] = value
      }
      this.dataset.bundleProductHandle = productInfo.dataset.bundleProductHandle || "", this.dataset.bundleProductVariantId = productInfo.dataset.bundleProductVariantId || "", this.dataset.bundleMaxItems = productInfo.dataset.bundleMaxItems || "";
      for (const [key, value] of Object.entries(productInfo.dataset)) key.startsWith("style") && (this.dataset[key] = value)
    }
    updateOptionsPocSources(html) {
      const selectors = [".liquid-pdp__variant-selector-wrapper", ".js-your-cut-selector", "product-pack-selector", "product-colors", ".t-custom-pack-wrapper", "pdp-product-context"];
      for (const selector of selectors) {
        const current = this.querySelector(selector),
          next = html.querySelector(selector);
        current && next && current.replaceWith(next.cloneNode(!0))
      }
    }
    updateOptionsPocFormState(html, variantId) {
      const nextForm = html.querySelector("product-form"),
        currentForm = this.querySelector("product-form");
      if (!nextForm || !currentForm) return;
      const nextVariantInput = nextForm.querySelector('input[name="id"]'),
        currentVariantInput = currentForm.querySelector('input[name="id"]');
      currentVariantInput && (currentVariantInput.value = variantId || nextVariantInput?.value || "", currentVariantInput.disabled = !!nextVariantInput?.disabled, currentVariantInput.dispatchEvent(new Event("change", {
        bubbles: !0
      })));
      const nextSubmit = nextForm.querySelector('button[type="submit"]'),
        currentSubmit = currentForm.querySelector('button[type="submit"]');
      if (nextSubmit && currentSubmit) {
        currentSubmit.disabled = nextSubmit.disabled;
        const nextText = nextSubmit.querySelector(".js-button-text"),
          currentText = currentSubmit.querySelector(".js-button-text");
        nextText && currentText && (currentText.textContent = nextText.textContent)
      }
      const nextNotifyInput = nextForm.querySelector('input[name="variant_id"]'),
        currentNotifyInput = currentForm.querySelector('input[name="variant_id"]');
      nextNotifyInput && currentNotifyInput && (currentNotifyInput.value = nextNotifyInput.value), this.syncShopPayButtonState()
    }
    handleTypeChange({
      data: {
        event,
        target
      }
    }) {
      if (!this.contains(event.target)) return;
      this._oosOriginalContext = null, this.hideOosSubstituteBubble(), this.exitBundleMode();
      const productUrl = target.value,
        productId = Number(target.dataset.productId),
        variantId = this.keepSize(productId);
      this.renderProductInfo({
        requestUrl: this.buildRequestUrlWithParams(productUrl, [], !1, variantId),
        callback: this.handleDataUpdateBig(productUrl)
      })
    }
    handleProductChange({
      data: {
        event,
        target
      }
    }) {
      if (!this.contains(event.target)) return;
      this._oosOriginalContext = null, this.hideOosSubstituteBubble(), this.isCustomPackEligible() && !event.target.closest("t-custom-pack") && this.exitBundleMode();
      const productId = Number(target.dataset.productId);
      let productFound = this.jsonData.packs_data_json.find(product => product.id === productId);
      productFound || (productFound = this.jsonData.singles_data_json.find(product => product.id === productId)), productFound && (window.hideFomoBadge && hideFomoBadge(), this.dataset.productId = Number(target.dataset.productId), this.dataset.productHandle = target.value, this.dataset.colorPack = target.dataset.colorPack, target.classList.contains("js-is-clearance") ? this.dataset.productClearance = !0 : this.dataset.productClearance = !1, this.dataset.isVarietyPacks == "true" && this.updateProductTitleFromJsonData(productFound), this.updateProductPriceFromProductData(productFound), this.deferSectionRender(() => {
        this.updateColorList(target.dataset.colorList), this.updateGallery(productFound);
        const productUrl = target.value,
          variantId = this.keepSize(productId);
        this.renderProductInfo({
          requestUrl: this.buildRequestUrlWithParams(productUrl, [], !1, variantId),
          callback: this.handleDataUpdate()
        }), this.updateFormState(productFound), this.sendDataLayerInfo(), this.updateProductGalleryPosition(productFound, {
          useFirstImageForPacks: !0
        }), this.dataset.productId && RecentlyViewed && RecentlyViewed.addProduct(this.dataset.productId, this.dataset.productCategory5), document.dispatchEvent(new CustomEvent("colorChanged"))
      }))
    }
    getPackSizeChangeContext(target) {
      const isClearanceMode = this.dataset.showOnlyClearance === "true",
        clearanceProductUrl = target.dataset.clearanceProductUrl?.trim(),
        productUrl = isClearanceMode && clearanceProductUrl ? clearanceProductUrl : target.value,
        productFound = this.getProductByHandle(productUrl),
        fallbackProductId = Number(target.dataset.productId),
        productId = productFound?.id || fallbackProductId,
        variantId = Number.isFinite(productId) ? this.keepSize(productId) : null;
      return {
        productUrl,
        variantId,
        label: target.closest("label")
      }
    }
    handlePackSizeChange({
      data: {
        event,
        target
      }
    }) {
      if (!this.contains(event.target)) return;
      this._oosOriginalContext = null, this.hideOosSubstituteBubble();
      const {
        productUrl,
        variantId,
        label
      } = this.getPackSizeChangeContext(target);
      if (!productUrl) return;
      const useFirstImageForPacks = target.dataset.size !== "Single";
      if (this.isCustomPackEligible()) {
        const targetSize = Number(target.dataset.size),
          isNumericTargetSize = Number.isFinite(targetSize) && targetSize > 0,
          customPackVisible = !!this.querySelector(".t-custom-pack-wrapper--shown"),
          fromSingle = this.dataset.productPackSize === "Single";
        if (customPackVisible && isNumericTargetSize && !fromSingle) {
          this.handlePackSizeChangeWithCustomPack(target, targetSize);
          return
        }
        this.exitBundleMode();
        const isBundleModeTarget = target.dataset.bundleMode === "true";
        this.deferSectionRender(() => {
          const updateCallback = this.handleDataUpdateBig(productUrl, "", label, null, {
            useFirstImageForPacks
          });
          this.renderProductInfo({
            requestUrl: this.buildRequestUrlWithParams(productUrl, [], !1, variantId),
            callback: html => {
              updateCallback(html), this.setBundleMode(isBundleModeTarget), target.dataset.size === "Single" && this.ensureBundleUiHidden()
            }
          })
        });
        return
      }
      this.deferSectionRender(() => {
        const updateCallback = this.handleDataUpdateBig(productUrl, "", label, null, {
          useFirstImageForPacks
        });
        this.renderProductInfo({
          requestUrl: this.buildRequestUrlWithParams(productUrl, [], !1, variantId),
          callback: html => {
            updateCallback(html), this.reapplyFormStateForEligiblePack()
          }
        })
      })
    }
    reapplyFormStateForEligiblePack() {
      if (!this.isCustomPackEligible()) return;
      const productFound = this.getProductById(Number(this.dataset.productId));
      productFound && this.updateFormState(productFound)
    }
    changeFullSection(productUrl, updateUrl = !0, params = [], options = {}) {
      this.renderProductInfo({
        requestUrl: this.buildRequestUrlWithParams(productUrl, [], !1, null, params),
        callback: this.handleUpdateFullProductInfo(productUrl, updateUrl, options)
      })
    }
    renderProductInfo({
      requestUrl,
      callback
    }) {
      if (this.abortController?.abort(), this.abortController = new AbortController, this.responseCache.has(requestUrl)) {
        const cachedHtml = this.responseCache.get(requestUrl);
        callback(cachedHtml);
        return
      }
      fetch(requestUrl, {
        signal: this.abortController.signal
      }).then(response => response.text()).then(responseText => {
        const html = new DOMParser().parseFromString(responseText, "text/html");
        this.closest("quick-modal") && typeof window.namespaceQuickModalProductHtml == "function" && window.namespaceQuickModalProductHtml(html), this.responseCache.set(requestUrl, html), callback(html)
      }).catch(error => {
        error.name === "AbortError" ? (console.error("Fetch aborted by user"), this.querySelectorAll("label").forEach(label => {
          label.classList.remove("loading")
        }), this.querySelectorAll(".loading__spinner").forEach(spinner => {
          spinner.classList.add("hidden")
        })) : (console.error(error), this.querySelector("product-form")?.classList.remove("loading"), this.isCustomPackEligible() && this.isBundleMode && this.updateBundleModeUi())
      })
    }
    handleDataUpdate() {
      return this.querySelector("product-form").classList.add("loading"), html => {
        [() => this.dataset.isVarietyPacks == "false" ? this.updateProductTitle(html) : null, () => this.dataset.isVarietyPacks == "false" ? this.updateProductDescription(html) : null, () => this.dataset.isVarietyPacks == "true" ? this.updateProductPrice(html) : null, () => this.dataset.isVarietyPacks == "true" ? this.updateProductStarRating(html) : null, () => this.dataset.isVarietyPacks == "true" ? this.updateProductDescriptionVariety(html) : null, () => this.updateProductPrice(html), () => this.updateProductInfoData(html), () => this.updateOptionValues(html).then(), () => this.updateSizeChartButton(html), () => this.updateSizeChartModal(html), () => this.updateAfterpay(html), () => this.updatePromoCountdownCallout(html), () => this.updateProductPriceBlock(html), () => this.updateDiscountCode(html), () => updateGalleryPromoText(html), () => updateVdayBadge(html), () => this.updateBelowAtcModals(html), () => this.updatePackSelectors(html), () => this.updateUpgradeBar(html), () => this.updatePackProgress(html), () => this.updateUiFooter(html), () => this.updateUso(html), () => this.updateExpectedShipping(html), () => this.updateStyleItWith(html), () => this.closest("quick-add-modal") ? null : this.updateRebuyRecommendations(html)].forEach(update => update()), this.syncManualDiscountPriceUi(), this.querySelector("product-form").classList.remove("loading"), window.fadeInAnimatedElements && window.fadeInAnimatedElements();
        const viewFullDetails = document.querySelector(".js-quick-modal-view-full-details");
        if (viewFullDetails) {
          const baseHref = `${Shopify.routes.root}products/${this.dataset.productHandle}`;
          viewFullDetails.href = this.viewFullDetailsHref(baseHref)
        }
      }
    }
    handleDataUpdateBig(productUrl, updateType = "", label = null, target = null, options = {}) {
      if (this.querySelector("product-form").classList.add("loading"), this.isCustomPackEligible() && this.isBundleMode) {
        const pendingSubmitButton = this.querySelector('product-form form button[type="submit"]');
        pendingSubmitButton && (pendingSubmitButton.disabled = !0)
      }
      return html => {
        const preparedHtml = this.prepareFullProductInfoHtml(html, options),
          variant = this.getSelectedVariant(preparedHtml);
        [() => this.updateProductInfoData(preparedHtml), () => this.updateURL(productUrl, variant?.id), () => this.updateProductTitle(preparedHtml), () => this.updateProductDescription(preparedHtml), () => this.updateProductPrice(preparedHtml), () => this.updateProductPriceBlock(preparedHtml), () => this.updateDiscountCode(preparedHtml), () => updateGalleryPromoText(preparedHtml), () => updateVdayBadge(preparedHtml), () => updateType === "style" ? this.updateProductStarRating(preparedHtml) : null, () => this.updateOptionValues(preparedHtml).then(), () => this.updateVariantInputs(variant?.id), () => this.updateYourCutSelector(preparedHtml), () => this.updateFamilySelector(preparedHtml), () => updateType === "style" ? this.updateStyleSelectionWithJs(target) : this.updateStyleSelectors(preparedHtml), () => this.updateColors(preparedHtml), () => this.updateProductForm(preparedHtml), () => this.updateAfterpay(preparedHtml), () => this.updatePromoCountdownCallout(preparedHtml), () => this.isCustomPackEligible() ? this.updateTCustomPackWrapper(preparedHtml) : null, () => this.updatePackSelectors(preparedHtml), () => this.updateUpgradeBar(preparedHtml), () => this.updatePackProgress(preparedHtml), () => this.updateUiFooter(preparedHtml), () => this.updateBxgy(preparedHtml), () => this.updateBelowPdpAppContent(preparedHtml), () => this.updateModalWrapper(preparedHtml), () => this.updatePdpProductContext(preparedHtml), () => this.sendDataLayerInfo(), () => this.updateSizeChartButton(preparedHtml), () => this.updateSizeChartModal(preparedHtml), () => this.updateCompleteTheLook(preparedHtml), () => this.updateStyleItWith(preparedHtml), () => this.updateExpectedShipping(preparedHtml), () => this.dataset.noPdpAppData === "true" ? null : this.updateProductGalleryFromHtml(preparedHtml), () => this.updateBelowAtcModals(preparedHtml), () => this.updateAvailableInTarget(preparedHtml), () => updateType === "style" ? this.updateOkendoReviews() : null, () => window.hideFomoBadge ? hideFomoBadge() : null, () => window.showLowStockBadge ? showLowStockBadge({
          checkFirst: !0
        }) : null, () => updateInsiderClubUpsell(preparedHtml, this), () => this.closest("quick-add-modal") ? null : this.updateRebuyRecommendations(preparedHtml)].forEach(update => update()), this.isCustomPackEligible() && this.isBundleMode && this.enterBundleMode().finally(() => this.updateBundleModeUi()), this.syncManualDiscountPriceUi(), this.querySelector("product-form").classList.remove("loading"), window.fadeInAnimatedElements && window.fadeInAnimatedElements();
        const viewFullDetails = document.querySelector(".js-quick-modal-view-full-details");
        if (viewFullDetails) {
          const baseHref = this.dataset.country === "US" ? this.dataset.url : `/${this.dataset.locale}-${this.dataset.country}/products/${this.dataset.productHandle}`;
          viewFullDetails.href = this.viewFullDetailsHref(baseHref)
        }
        label && (label.classList.remove("loading"), label.querySelector(".loading__spinner")?.classList.add("hidden"))
      }
    }
    handleUpdateFullProductInfo(productUrl, updateUrl, options = {}) {
      return this.querySelector("product-form").classList.add("loading"), html => {
        const preparedHtml = this.prepareFullProductInfoHtml(html, options),
          preparedProductInfo = preparedHtml.querySelector("product-info");
        !updateUrl && preparedProductInfo && (preparedProductInfo.dataset.updateUrl = "false");
        const variant = this.getSelectedVariant(preparedHtml);
        [() => updateUrl ? this.updateURL(productUrl, variant?.id) : null, () => this.updateFullProductInfo(preparedHtml), () => this.updateBelowPdpAppContent(preparedHtml), () => this.updateOkendoReviews(), () => this.closest("quick-add-modal") ? null : this.updateRebuyRecommendations(preparedHtml)].forEach(update => update()), this.querySelector("product-form").classList.remove("loading"), window.fadeInAnimatedElements && window.fadeInAnimatedElements(), updateClearanceProgressBar(this), document.dispatchEvent(new CustomEvent("product-info-updated"));
        let imageUrl = null;
        const firstProductImage = preparedHtml.querySelector(".liquid-pdp__gallery-main").querySelector(".first-product-image");
        firstProductImage && (imageUrl = firstProductImage.querySelector("img").src);
        const productInfo = preparedHtml.querySelector("product-info");
        if (productInfo) {
          const contents = [{
            id: productInfo.dataset.productId,
            variantId: productInfo.dataset.variantId,
            sku: productInfo.dataset.sku,
            item_price: Number(productInfo.dataset.productPrice),
            title: productInfo.dataset.productTitle,
            handle: productInfo.dataset.productHandle,
            category: productInfo.dataset.productCategory,
            url: getProductUrl(productInfo.dataset.url),
            image: imageUrl,
            quantity: 1,
            type: "product"
          }];
          sendViewContent(productInfo.dataset.ecommerceCurrency, contents)
        }
      }
    }
    prepareFullProductInfoHtml(html, options = {}) {
      if (!options.useFirstImageForPacks || (html.querySelector("product-info")?.dataset?.productPackSize || "Single") === "Single") return html;
      const preparedHtml = html.cloneNode(!0),
        preparedProductInfo = preparedHtml.querySelector("product-info"),
        productGallery = Array.from(preparedHtml.querySelectorAll("product-gallery")).find(el => !el.closest("t-custom-pack")) || null;
      return preparedProductInfo && (preparedProductInfo.dataset.selectedVariantImagePosition = "1"), productGallery && (productGallery.dataset.useFirstImageOnLoad = "true", productGallery.dataset.useFirstImageForPacks = "true"), preparedHtml
    }
    findVariantFromOptions(selectedValues) {
      const productId = Number(this.dataset.productId),
        productFound = this.getProductById(productId);
      return productFound ? productFound.variants.find(variant => selectedValues.every((value, index) => variant[`option${index+1}`] === value)) : null
    }
    updateFormState(productFound) {
      const variantSelects = this.querySelector("variant-selects");
      if (!variantSelects) return;
      const optionGroups = variantSelects.querySelectorAll("variant-selects .liquid-pdp__variant-selector-buttons"),
        selectedInputs = Array.from(optionGroups).map(group => group.querySelector("input:checked")).filter(input => input !== null).map(input => input.value);
      this.dataset.selectedSize = selectedInputs.join(" / ");
      const form = this.querySelector("product-form form");
      if (form.querySelectorAll('input[name^="properties[_"]').forEach(input => input.remove()), this.dataset.productClearance === "true") {
        const clearanceInput = document.createElement("input");
        clearanceInput.type = "hidden", clearanceInput.name = "properties[_clearance]", clearanceInput.value = "true";
        const typeInput = document.createElement("input");
        typeInput.type = "hidden", typeInput.name = "properties[_type]", typeInput.value = this.dataset.pageType === "page" ? "PDP" : this.dataset.pageType === "popup" ? "popup" : "Bundle Builder";
        const preClearanceInput = document.createElement("input");
        preClearanceInput.type = "hidden", preClearanceInput.name = "properties[_pre_clearance_price]", preClearanceInput.value = this.dataset.productCompareAtPriceFormatted || "", form.appendChild(clearanceInput), form.appendChild(typeInput), form.appendChild(preClearanceInput)
      } else this.dataset.productPackSize;
      this.allOptionsSelected = selectedInputs.length === optionGroups.length;
      const submitButton = this.querySelector('product-form form button[type="submit"]'),
        submitButtonText = submitButton.querySelector(".js-button-text");
      if (!this.allOptionsSelected) {
        submitButton.disabled = !0, submitButtonText.innerHTML = this.isCustomPackEligible() && this.isBundleMode ? this.getSubmitButtonText() : submitButton.dataset.selectSizeText, this.updateURL(this.dataset.productHandle, ""), this.updateProductInfoDataFromJsonData(productFound);
        return
      }
      if (this.isCustomPackEligible() && this.isBundleMode) {
        const ready = this.isBundleReady();
        submitButton.disabled = !ready, submitButtonText.innerHTML = this.getSubmitButtonText(), this.dataset.productAvailable = "true";
        return
      }
      const selectedVariant = this.findVariantFromOptions(selectedInputs);
      if (!selectedVariant) {
        const t = getPdpTranslations();
        variantSelects.querySelectorAll("input:checked").forEach(input => {
          input.checked = !1
        }), optionGroups.forEach(group => {
          const sizeDisplay = group.previousElementSibling?.querySelector(".js-selected-size-display");
          sizeDisplay && (sizeDisplay.textContent = t.choose_size || "Choose a Size")
        }), this.dataset.selectedSize = "", this.allOptionsSelected = !1, this.querySelectorAll('product-colors input[name*="curated-pack-selector"]').forEach(input => {
          input.classList.remove("disabled"), input.dataset.disabled = "false"
        }), this.querySelectorAll("product-colors input").forEach(input => {
          const img = input.closest("label")?.querySelector("img");
          img && img.dataset.originalSrc && (img.src = img.dataset.originalSrc)
        }), submitButton.disabled = !0, submitButtonText.innerHTML = submitButton.dataset.selectSizeText, this.dataset.productAvailable = !1, this.updateURL(this.dataset.productHandle, ""), this.updateProductInfoDataFromJsonData(productFound);
        return
      }
      if (selectedVariant.oos_substitute) {
        const sub = selectedVariant.oos_substitute;
        this._oosOriginalContext || (this._oosOriginalContext = {
          productHandle: this.dataset.productHandle,
          variants: productFound.variants
        }), this.updateProductAvailableState(productFound);
        const productUrl = `${Shopify.routes.root}products/${sub.product_handle}`;
        this._isOosSubstituteSwap = !0;
        const updateCallback = this.handleDataUpdateBig(productUrl);
        this.renderProductInfo({
          requestUrl: this.buildRequestUrlWithParams(productUrl, [], !1, sub.variant_id),
          callback: html => {
            updateCallback(html), this._isOosSubstituteSwap = !1, this.showOosSubstituteBubble(sub.text)
          }
        });
        return
      }
      this.hideOosSubstituteBubble(), this.dataset.variantId = selectedVariant.id, this.dataset.sku = selectedVariant.sku, this.dataset.lowStockVariant = selectedVariant.low_stock;
      const formInput = this.querySelector('product-form form input[name="id"]');
      if (formInput.value = selectedVariant.id, formInput.disabled = !selectedVariant.available, this.updateURL(this.dataset.productHandle, selectedVariant.id), this.updateProductInfoDataFromJsonData(productFound, selectedVariant), window.hideFomoBadge && hideFomoBadge(), selectedVariant.low_stock && window.showLowStockBadge && showLowStockBadge({
          checkFirst: !1
        }), !selectedVariant.available) {
        if (this.isCustomPackEligible() && !this.isBundleMode && this.dataset.productClearance !== "true") {
          this.setBundleMode(!0), this.revealTCustomPack();
          return
        }
        submitButton.disabled = !0, submitButtonText.innerHTML = submitButton.dataset.soldOutText, this.dataset.productAvailable = !1;
        const klaviyoForm = this.querySelector("klaviyo-notify-me");
        if (klaviyoForm) {
          const variantIdInput = klaviyoForm.querySelector('input[name="variant_id"]');
          variantIdInput && (variantIdInput.value = selectedVariant.id);
          const formButton = klaviyoForm.querySelector('button[type="submit"]');
          formButton && (formButton.dataset.productId = this.dataset.productId, formButton.dataset.variantId = selectedVariant.id, formButton.dataset.productTitle = this.dataset.productTitle, formButton.dataset.productUrl = this.dataset.url)
        }
        this.dataset.isVarietyPacks == "false" && this.updateProductAvailableState(productFound);
        return
      }
      const bundleNotReady = this.isCustomPackEligible() && this.isBundleMode && (!this.isBundleReady() || this.isBundleRenderInFlight());
      submitButton.disabled = bundleNotReady, submitButtonText.innerHTML = this.isCustomPackEligible() && this.isBundleMode ? this.getSubmitButtonText() : submitButton.dataset.addToCartText, this.dataset.productAvailable = !0, this.dataset.isVarietyPacks == "false" && this.updateProductAvailableState(productFound), this.sendDataLayerInfo()
    }
    updateProductAvailableState(productFound) {
      const productFoundOptionsSize = productFound.options?.length,
        variantSelects = this.querySelector("variant-selects");
      if (!variantSelects) return;
      const selectedOptions = {};
      variantSelects.querySelectorAll("input:checked").forEach(input => {
        selectedOptions[input.name] = input.value
      }), this.querySelectorAll("product-colors input").forEach(input => {
        const colorProductId = Number(input.dataset.productId);
        let productFound2 = this.jsonData.packs_data_json.find(product => product.id === colorProductId);
        if (productFound2 || (productFound2 = this.jsonData.singles_data_json.find(product => product.id === colorProductId)), !productFound2) return;
        const variantFound = productFound2.variants.find(variant => variant.title === this.dataset.selectedSize);
        if (!variantFound) {
          productFoundOptionsSize === productFound2.options?.length && (input.classList.add("disabled"), input.dataset.disabled = "true");
          const img2 = input.closest("label")?.querySelector("img");
          img2 && img2.dataset.originalSrc && (img2.src = img2.dataset.originalSrc);
          return
        }
        let variantAvailable = variantFound.available;
        (input.dataset.oosSubSizes ? input.dataset.oosSubSizes.split(", ") : []).includes(variantFound.option1) && (variantAvailable = !0), productFound2.is_preorder && (variantAvailable = !0), variantAvailable ? (input.classList.remove("disabled"), input.dataset.disabled = "false") : (input.classList.add("disabled"), input.dataset.disabled = "true");
        const img = input.closest("label")?.querySelector("img");
        img && img.dataset.originalSrc && (variantFound.oos_substitute?.product_image ? img.src = variantFound.oos_substitute.product_image : img.src = img.dataset.originalSrc)
      });
      const productColors = this.querySelector("product-colors");
      productColors && productColors.querySelectorAll(".liquid-pdp__product-color-swatches-wrapper").forEach(wrapper => {
        const labels = Array.from(wrapper.querySelectorAll("label")),
          swatchLimit = Number(wrapper.dataset.swatchLimit) || this.firstLoadLimit,
          isLabelDisabled = label => label.querySelector("input").classList.contains("disabled"),
          prioritized = [...labels.filter(label => !isLabelDisabled(label)), ...labels.filter(isLabelDisabled)],
          visibleLabels = new Set(prioritized.slice(0, swatchLimit));
        labels.forEach(label => {
          label.classList.toggle("liquid-pdp__product-color-swatch--hidden", !visibleLabels.has(label))
        });
        const button = wrapper.querySelector(".liquid-pdp__singles-swatches__toggle");
        button && wrapper.appendChild(button), this.checkNumberOfVisibleSwatches(labels, wrapper)
      }), handleNotReturningSwatches(this)
    }
    updateProductGalleryPosition(productFound, options = {}) {
      if (options.useFirstImageForPacks && this.isPackProduct(productFound)) {
        const gallery = this.productGallery;
        if (gallery?.swiper) {
          const hasVideoAtPosition0 = gallery.swiperElement?.querySelector(".swiper-wrapper > .swiper-slide:first-child")?.classList.contains("js-carousel-video");
          requestAnimationFrame(() => {
            gallery.swiper.slideTo(hasVideoAtPosition0 ? 1 : 0, 0)
          })
        }
        return
      }
      const variantFound = productFound.variants.find(variant => variant.title === this.dataset.selectedSize);
      if (!variantFound) return;
      const selectedVariantImagePosition = variantFound.featured_image_position;
      selectedVariantImagePosition && this.productGallery.goToPosition(selectedVariantImagePosition)
    }
    isPackProduct(productFound) {
      return !!productFound && productFound.pack_size != null && productFound.pack_size !== "Single"
    }
    checkNumberOfVisibleSwatches(labels, wrapper) {
      if (!wrapper) return;
      const toggle = wrapper.querySelector(".liquid-pdp__singles-swatches__toggle");
      if (!toggle) return;
      let visibleLabelsCount = 0,
        invisibleLabelsCount = 0,
        hiddenSelectableLabelsCount = 0;
      const swatchLimit = Number(wrapper.dataset.swatchLimit) || this.firstLoadLimit;
      labels.forEach(label => {
        const input = label.querySelector("input");
        label.classList.contains("liquid-pdp__product-color-swatch--hidden") && !input?.classList.contains("disabled") && hiddenSelectableLabelsCount++, window.getComputedStyle(label).display === "none" ? invisibleLabelsCount++ : visibleLabelsCount++
      }), hiddenSelectableLabelsCount === 0 ? toggle.classList.add("hide") : visibleLabelsCount < swatchLimit && invisibleLabelsCount > 0 ? (toggle.classList.add("hide"), wrapper.classList.contains("showing-all-swatches") || wrapper.classList.add("showing-all-swatches")) : toggle.classList.remove("hide")
    }
    updateColorList(colorList) {
      const colorDisplay = this.querySelector("#color-display");
      if (colorDisplay) {
        colorDisplay.dataset.colorList = colorList;
        const productColors = this.querySelector("product-colors");
        productColors && productColors.setupToggleColors()
      }
    }
    updateGallery(productFound) {
      const gallery = this.querySelector("product-gallery");
      gallery && productFound.media && productFound.media.length > 0 && gallery.updateGalleryMedia(productFound.media, productFound.carousel_video, this.jsonData.video_data, productFound.media_test)
    }
    getSelectedVariant(productInfoNode) {
      const selectedVariant = productInfoNode.querySelector("variant-selects [data-selected-variant]")?.innerHTML;
      return selectedVariant ? JSON.parse(selectedVariant) : null
    }
    updateOptionValues(html) {
      return new Promise(resolve => {
        const variantSelects = html.querySelector("variant-selects");
        if (variantSelects && this.variantSelectors) {
          const existingSizeOptions = this.variantSelectors.querySelector(".size-options-wrapper");
          if (HTMLUpdateUtility.viewTransition(this.variantSelectors, variantSelects, []), existingSizeOptions) {
            const newSizeOptionsWrapper = this.variantSelectors.querySelector(".size-options-wrapper");
            newSizeOptionsWrapper && newSizeOptionsWrapper.replaceWith(existingSizeOptions)
          }
        }
        resolve()
      })
    }
    updateColors(html) {
      if (this.dataset.isVarietyPacks == "true" || this._isOosSubstituteSwap) return;
      const productColors = html.querySelector("product-colors");
      productColors && this.productColors && HTMLUpdateUtility.viewTransition(this.productColors, productColors, [])
    }
    updateColorsWithJsonData(html) {
      const colorsWays = html.querySelector("product-colors #color-display"),
        oldColorsWays = this.productColors.querySelector("#color-display");
      colorsWays && this.productColors.querySelector("#color-display") && HTMLUpdateUtility.viewTransition(oldColorsWays, colorsWays, []);
      const selectedSize = this.selectedSize;
      if (!selectedSize) return;
      const singlesDataJson = this.jsonData.singles_data_json;
      singlesDataJson && singlesDataJson.forEach(product => {
        const productHandle = product.handle,
          foundColorInput = this.querySelector(`product-colors input[value="${productHandle}"]`);
        if (!foundColorInput) return;
        const foundVariant = product.variants.find(variant => variant.title === selectedSize);
        foundVariant && (foundVariant.available || product.is_preorder ? foundColorInput.classList.remove("disabled") : foundColorInput.classList.add("disabled"))
      })
    }
    updateFamilySelector(html) {
      const productStyle = html.querySelector("product-style.family-selector");
      productStyle && HTMLUpdateUtility.viewTransition(this.productFamily, productStyle, [])
    }
    updateStyleSelectors(html) {
      const productStyles = html.querySelectorAll("product-style[data-style]");
      productStyles.length > 0 && productStyles.forEach(productStyle => {
        const productStyleHandle = productStyle.dataset.style,
          thisProductStyle = this.querySelector(`product-style[data-style="${productStyleHandle}"]`);
        productStyleHandle && thisProductStyle && HTMLUpdateUtility.viewTransition(thisProductStyle, productStyle, [])
      })
    }
    updatePackSelectors(html) {
      const packSelectors = html.querySelector("product-pack-selector");
      packSelectors && this.packSelectors && HTMLUpdateUtility.viewTransition(this.packSelectors, packSelectors, [])
    }
    updateUpgradeBar(html) {
      const next = html.querySelector("[data-upgrade-bar]"),
        current = this.querySelector("[data-upgrade-bar]");
      if (next && current) current.replaceWith(next.cloneNode(!0));
      else if (next && !current) {
        const priceRow = this.querySelector(".liquid-pdp__price-row");
        priceRow ? priceRow.appendChild(next.cloneNode(!0)) : this.querySelector("product-pack-selector")?.insertAdjacentElement("afterend", next.cloneNode(!0))
      } else !next && current && current.remove()
    }
    updatePackProgress(html) {
      const next = html.querySelector(".pack-progress"),
        current = this.packProgress;
      if (!next || !current) return;
      current.classList.toggle("pack-progress--hidden", next.classList.contains("pack-progress--hidden")), current.style.setProperty("--pack-progress", next.style.getPropertyValue("--pack-progress")), current.style.setProperty("--discount-font-size", next.style.getPropertyValue("--discount-font-size")), current.style.setProperty("--tier-center", next.style.getPropertyValue("--tier-center")), current.classList.toggle("pack-progress--full", next.classList.contains("pack-progress--full")), current.classList.toggle("pack-progress--base-tier", next.classList.contains("pack-progress--base-tier")), current.classList.toggle("pack-progress--single", next.classList.contains("pack-progress--single")), current.dataset.currentPackSize = next.dataset.currentPackSize || "", current.querySelectorAll(".pack-progress__upto").forEach(curUpto => {
        const variant = curUpto.classList.contains("pack-progress__upto--single") ? "pack-progress__upto--single" : "pack-progress__upto--packs",
          nxtUpto = next.querySelector("." + variant);
        nxtUpto && curUpto.innerHTML !== nxtUpto.innerHTML && (curUpto.innerHTML = nxtUpto.innerHTML, curUpto.dataset.maxDiscount = nxtUpto.dataset.maxDiscount)
      });
      const nextData = next.dataset.packPriceData || "";
      if ((current.dataset.packPriceData || "") !== nextData) {
        current.dataset.packPriceData = nextData;
        const currentLabels = current.querySelector(".pack-progress__labels"),
          nextLabels = next.querySelector(".pack-progress__labels");
        currentLabels && nextLabels && currentLabels.replaceWith(nextLabels.cloneNode(!0)), current.querySelectorAll(".pack-progress__divider").forEach(d => d.remove());
        const nextDividers = next.querySelectorAll(".pack-progress__divider"),
          newLabels = current.querySelector(".pack-progress__labels");
        nextDividers.forEach(d => current.insertBefore(d.cloneNode(!0), newLabels))
      } else {
        const nextLabels = next.querySelectorAll(".pack-progress__label");
        current.querySelectorAll(".pack-progress__label").forEach((label, i) => {
          const nxtLabel = nextLabels[i];
          nxtLabel && label.classList.toggle("pack-progress__label--reached", nxtLabel.classList.contains("pack-progress__label--reached"))
        })
      }
      this.applyPackProgressBoost()
    }
    applyPackProgressBoost() {
      const bar = this.packProgress;
      if (!bar) return;
      const packSize = parseInt(bar.dataset.currentPackSize, 10),
        isWeeklyDeal = this.dataset.isWeeklyDeal === "true",
        isClearance = this.dataset.productClearance === "true",
        hasBoost = isWeeklyDeal || isClearance,
        normalDisc = this.getPackProgressNormalDisc(bar, packSize);
      if (bar.querySelectorAll(".pack-progress__label").forEach(label => {
          label.classList.remove("pack-progress__label--boosted");
          const np = parseInt(label.dataset.normalPpi, 10),
            priceEl = label.querySelector(".pack-progress__label-price");
          priceEl && Number.isFinite(np) && (priceEl.textContent = this.formatPackProgressMoney(np))
        }), !hasBoost) {
        bar.classList.remove("pack-progress--has-boost"), this.setPackProgressDiscountTarget(normalDisc);
        return
      }
      const boosted = this.computeBoostedDiscountAndPpi(packSize, isWeeklyDeal, isClearance);
      bar.classList.add("pack-progress--has-boost");
      const currentLabel = bar.querySelector(`.pack-progress__label[data-size="${packSize}"]`);
      if (currentLabel) {
        currentLabel.classList.add("pack-progress__label--boosted");
        const priceEl = currentLabel.querySelector(".pack-progress__label-price");
        priceEl && (priceEl.textContent = this.formatPackProgressMoney(boosted.ppi))
      }
      this.setPackProgressDiscountTarget(boosted.disc)
    }
    getPackProgressNormalDisc(bar, packSize) {
      const data = bar.dataset.packPriceData || "";
      for (const entry of data.split(",")) {
        const parts = entry.split(":");
        if (parseInt(parts[1], 10) === packSize) return parseInt(parts[3], 10) || 0
      }
      return 0
    }
    computeBoostedDiscountAndPpi(packSize, isWeeklyDeal, isClearance) {
      const priceDollars = parseFloat(this.dataset.productPrice) || 0,
        capDollars = parseFloat(this.dataset.productCompareAtPrice) || priceDollars,
        weeklyDealPct = parseFloat(this.dataset.weeklyDealDiscountPercentage) || 0;
      let priceCents = Math.round(priceDollars * 100);
      if (isWeeklyDeal && !isClearance && weeklyDealPct > 0) {
        const da = Math.floor(priceCents * weeklyDealPct / 100);
        priceCents = priceCents - da
      }
      const capCents = Math.round(capDollars * 100),
        disc = capCents > 0 ? Math.round((capCents - priceCents) / capCents * 100) : 0,
        ppi = packSize > 0 ? Math.floor(priceCents / packSize) : 0;
      return {
        disc,
        ppi
      }
    }
    setPackProgressDiscountTarget(targetDisc) {
      const num = this.packProgress?.querySelector(".pack-progress__discount-num");
      if (!num) return;
      const newVal = parseInt(targetDisc, 10) || 0,
        prev = parseInt(num.dataset.discount, 10);
      Number.isFinite(prev) && !num.dataset.flipValue && (num.dataset.flipValue = String(prev)), newVal > 0 && window.animateNumberFlip ? window.animateNumberFlip(num, newVal) : (num.textContent = newVal > 0 ? String(newVal) : "", num.dataset.flipValue = String(newVal)), num.dataset.discount = newVal
    }
    formatPackProgressMoney(cents) {
      const amt = Number(cents);
      return Number.isFinite(amt) ? window.Shopify?.formatMoney ? window.Shopify.formatMoney(amt) : `$${(amt/100).toFixed(2)}` : ""
    }
    updateProductTitle(html) {
      const productTitle = html.querySelector(".js-product-title"),
        productInfo = html.querySelector("product-info");
      this.shouldUseProductTitle() && productTitle && productInfo?.dataset.productTitle && (productTitle.textContent = productInfo.dataset.productTitle), productTitle && this.productTitle && HTMLUpdateUtility.viewTransition(this.productTitle, productTitle, [])
    }
    shouldUseProductTitle() {
      return this.closest("quick-modal")?.dataset.useProductTitle === "true"
    }
    updateProductDescriptionVariety(html) {
      const productDescriptionVariety = html.querySelector(".js-product-description-variety");
      productDescriptionVariety && this.productDescriptionVariety && HTMLUpdateUtility.viewTransition(this.productDescriptionVariety, productDescriptionVariety, [])
    }
    updateProductTitleFromJsonData(productFound) {
      const productTitle = this.querySelector(".js-product-title");
      productTitle && (productTitle.innerHTML = productFound.title)
    }
    updateProductInfoDataFromJsonData(productFound = null, selectedVariant = null) {
      productFound && (this.dataset.productId = productFound.id, this.dataset.url = `/products/${productFound.handle}`, this.dataset.productHandle = productFound.handle, this.dataset.productTitle = productFound.title, this.applyPriceUiData(productFound.price_ui, productFound.pack_size)), selectedVariant && (this.dataset.variantId = selectedVariant.id, this.dataset.sku = selectedVariant.sku, this.dataset.lowStockVariant = selectedVariant.low_stock)
    }
    updateProductInfoData(html) {
      if (this._isOosSubstituteSwap) return;
      const productInfo = html.querySelector("product-info");
      if (productInfo) {
        this.dataset.productAvailable = this.isCustomPackEligible() && this.isBundleMode ? "true" : productInfo.dataset.productAvailable, this.dataset.productPackSize = productInfo.dataset.productPackSize, this.dataset.membershipStatus = productInfo.dataset.membershipStatus, this.dataset.customerId = productInfo.dataset.customerId, this.dataset.colorPack = productInfo.dataset.colorPack, this.dataset.loginStatus = productInfo.dataset.loginStatus, this.dataset.packQuantity = productInfo.dataset.packQuantity, this.dataset.ecommerceCurrency = productInfo.dataset.ecommerceCurrency, this.dataset.productPrice = productInfo.dataset.productPrice, this.dataset.productPriceFormatted = productInfo.dataset.productPriceFormatted, this.dataset.productCompareAtPrice = productInfo.dataset.productCompareAtPrice, this.dataset.productCompareAtPriceFormatted = productInfo.dataset.productCompareAtPriceFormatted, this.dataset.productId = productInfo.dataset.productId, this.dataset.url = productInfo.dataset.url, this.dataset.productHandle = productInfo.dataset.productHandle, this.dataset.productTitle = productInfo.dataset.productTitle, this.dataset.productDiscount = productInfo.dataset.productDiscount, this.dataset.productBrand = productInfo.dataset.productBrand, this.dataset.productCategory = productInfo.dataset.productCategory, this.dataset.productCategory2 = productInfo.dataset.productCategory2, this.dataset.productCategory3 = productInfo.dataset.productCategory3, this.dataset.productCategory5 = productInfo.dataset.productCategory5, this.dataset.sku = productInfo.dataset.sku, this.dataset.lowStockVariant = productInfo.dataset.lowStockVariant, this.dataset.variantId = productInfo.dataset.variantId, this.dataset.isWeeklyDeal = productInfo.dataset.isWeeklyDeal, this.dataset.weeklyDealDiscountPercentage = productInfo.dataset.weeklyDealDiscountPercentage, this.dataset.productClearance = productInfo.dataset.productClearance, this.dataset.clearanceSelectTagged = productInfo.dataset.clearanceSelectTagged, this.dataset.clearanceBaseTagged = productInfo.dataset.clearanceBaseTagged, this.dataset.productFinalSale = productInfo.dataset.productFinalSale, this.dataset.pdpDiscountExcluded = productInfo.dataset.pdpDiscountExcluded, this.dataset.manualDiscountPercentage = productInfo.dataset.manualDiscountPercentage, this.syncPdpQuantitySelector(), this.dataset.bundleProductHandle = productInfo.dataset.bundleProductHandle || "", this.dataset.bundleProductVariantId = productInfo.dataset.bundleProductVariantId || "", this.dataset.bundleMaxItems = productInfo.dataset.bundleMaxItems || "", productInfo.hasAttribute("data-can-show-discount-progress-bar") ? this.setAttribute("data-can-show-discount-progress-bar", "") : this.removeAttribute("data-can-show-discount-progress-bar"), Object.entries(productInfo.dataset).filter(([k]) => k.startsWith("style")).forEach(([k, v]) => this.dataset[k] = v);
        let imageUrl = null;
        const firstProductImage = html.querySelector(".liquid-pdp__gallery-main").querySelector(".first-product-image");
        firstProductImage && (imageUrl = firstProductImage.querySelector("img").src);
        const contents = [{
          id: productInfo.dataset.productId,
          variantId: productInfo.dataset.variantId,
          sku: productInfo.dataset.sku,
          item_price: Number(productInfo.dataset.productPrice),
          title: productInfo.dataset.productTitle,
          handle: productInfo.dataset.productHandle,
          category: productInfo.dataset.productCategory,
          url: getProductUrl(productInfo.dataset.url),
          image: imageUrl,
          quantity: 1,
          type: "product"
        }];
        if (sendViewContent(productInfo.dataset.ecommerceCurrency, contents), updateInsiderClubUpsell(html, this), updateCashbackMessage(html), updateStoreCreditInfo(html, this), updatePdpModal(html), this.bxgyPrice) {
          const space = currencySymbol === "MX$" ? " " : "";
          this.bxgyPrice.textContent = `${currencySymbol}${space}${Number(productInfo.dataset.productPrice).toFixed(2)}`
        }
        document.querySelector('input[name="insider-club-upsell"]')?.checked ? document.querySelector("product-form shopify-accelerated-checkout")?.classList.add("hidden") : document.querySelector("product-form shopify-accelerated-checkout")?.classList.remove("hidden"), window.isMultiFamilyLp === !0 || window.isMenuWithPdp === !0 || this.dataset.updateUrl === "false" ? this.dataset.updateUrl = !1 : this.dataset.updateUrl = !0
      }
    }
    updateProductStarRating(html) {
      const productStarRating = html.querySelector(".js-product-star-rating");
      productStarRating && this.productStarRating && HTMLUpdateUtility.viewTransition(this.productStarRating, productStarRating, [])
    }
    updateProductPrice(html) {
      const productPrice = html.querySelector(".js-product-price");
      productPrice && this.productPrice && HTMLUpdateUtility.viewTransition(this.productPrice, productPrice, [])
    }
    updateProductPriceBlock(html) {
      const productPriceBlock = html.querySelector(".pdp-product-price-wrapper");
      productPriceBlock && this.productPriceBlock && (this.productPriceBlock.classList.remove("pdp-product-price-wrapper--deal-row-active", "pdp-product-price-wrapper--manual-discount-active"), HTMLUpdateUtility.viewTransition(this.productPriceBlock, productPriceBlock, [newPriceBlock => this.updateSelectedClearanceFinalPrice(newPriceBlock)], []), this.updatePackPerItemPriceBlock(html))
    }
    updatePackPerItemPriceBlock(html) {
      const nextPerItemPrices = Array.from(html.querySelectorAll(".pdp-price-and-discount__per-item-price"));
      this.querySelectorAll(".pdp-price-and-discount__per-item-price").forEach((currentPerItemPrice, index) => {
        const nextPerItemPrice = nextPerItemPrices[index],
          nextText = nextPerItemPrice?.textContent?.trim() || "",
          nextPerItemLabel = nextPerItemPrice?.dataset.perItemLabel;
        if (nextPerItemLabel && (currentPerItemPrice.dataset.perItemLabel = nextPerItemLabel), !nextPerItemPrice || nextPerItemPrice.hidden || !nextText) {
          currentPerItemPrice.innerHTML = nextPerItemPrice?.innerHTML || "", currentPerItemPrice.hidden = !0;
          return
        }
        currentPerItemPrice.innerHTML = nextPerItemPrice.innerHTML, currentPerItemPrice.hidden = !1
      })
    }
    get discountCodePlaceholder() {
      return this.querySelector(".pdp-price-and-discount__discount-placeholder")
    }
    insertDiscountCodePlaceholder() {
      if (this.discountCodePlaceholder) return;
      const topRow = this.productPriceBlock?.closest(".pdp-price-and-discount__top");
      if (!topRow) return;
      const placeholder = document.createElement("div");
      placeholder.className = "pdp-price-and-discount__discount-placeholder", placeholder.setAttribute("aria-hidden", "true"), topRow.insertAdjacentElement("afterend", placeholder)
    }
    removeDiscountCodePlaceholder() {
      this.discountCodePlaceholder?.remove()
    }
    insertDiscountCodeFromTemplate() {
      const templateBox = this.querySelector(".js-pdp-discount-code-template")?.content?.querySelector("manual-discount-code");
      if (!templateBox) return !1;
      const topRow = this.productPriceBlock?.closest(".pdp-price-and-discount__top");
      if (!topRow) return !1;
      const box = templateBox.cloneNode(!0);
      return box.classList.remove("anim-slide-up"), box.removeAttribute("data-animate"), this.removeDiscountCodePlaceholder(), topRow.insertAdjacentElement("afterend", box), !0
    }
    updateDiscountCode(html) {
      this.removeDiscountCodePlaceholder();
      const newDiscountCode = html.querySelector("manual-discount-code"),
        currentDiscountCode = this.discountCode;
      if (newDiscountCode && currentDiscountCode) {
        HTMLUpdateUtility.viewTransition(currentDiscountCode, newDiscountCode, [], []), currentDiscountCode.remove();
        return
      }
      if (newDiscountCode && !currentDiscountCode) {
        const priceBlock = this.productPriceBlock;
        if (priceBlock) {
          const newNodeWrapper = document.createElement("div");
          HTMLUpdateUtility.setInnerHTML(newNodeWrapper, newDiscountCode.outerHTML);
          const newNode = newNodeWrapper.firstChild,
            pricePerItem = priceBlock.closest(".pdp-price-and-discount")?.querySelector(".pdp-price-and-discount__per-item-price");
          (priceBlock.closest(".pdp-price-and-discount__top") || pricePerItem || priceBlock).insertAdjacentElement("afterend", newNode)
        }
        return
      }!newDiscountCode && currentDiscountCode && currentDiscountCode.remove()
    }
    updateCollapsibleWrapper(html) {
      const collapsibleWrapper = html.querySelector(".liquid-pdp__collapsible-wrapper");
      collapsibleWrapper && this.collapsibleWrapper && HTMLUpdateUtility.viewTransition(this.collapsibleWrapper, collapsibleWrapper, [])
    }
    updateProductForm(html) {
      const productForm = html.querySelector("product-form");
      if (productForm && this.productForm) {
        const existingShopPayButton = this.productForm.querySelector(".js-shop-pay-button");
        HTMLUpdateUtility.viewTransition(this.productForm, productForm, [], [newNode => {
          const submitButton = newNode.querySelector('form.js-product-form button[type="submit"]');
          existingShopPayButton && !newNode.querySelector(".js-shop-pay-button") && submitButton && submitButton.parentNode.insertBefore(existingShopPayButton.cloneNode(!0), submitButton);
          const shopPayButton = newNode.querySelector(".js-shop-pay-button");
          shopPayButton && submitButton && (shopPayButton.disabled = submitButton.disabled), newNode.classList.contains("anim-slide-up") && (newNode.setAttribute("data-animate-init", ""), newNode.classList.add("is-visible"))
        }])
      }
    }
    syncShopPayButtonState() {
      const shopPayButton = this.querySelector(".js-shop-pay-button");
      if (!shopPayButton) return;
      const submitButton = this.querySelector('form.js-product-form button[type="submit"]');
      submitButton && (shopPayButton.disabled = submitButton.disabled)
    }
    updateAfterpay(html) {
      const afterpay = html.querySelector(".afterpay-widget");
      afterpay && this.afterpay && HTMLUpdateUtility.viewTransition(this.afterpay, afterpay, [])
    }
    updatePromoCountdownCallout(html) {
      const nextCallout = html.querySelector(".promo-countdown-callout--pdp"),
        currentCallout = this.promoCountdownCallout;
      if (nextCallout && currentCallout) {
        HTMLUpdateUtility.viewTransition(currentCallout, nextCallout, []);
        return
      }
      if (nextCallout && !currentCallout) {
        this.querySelector(".liquid-pdp__builder-button-wrapper")?.insertAdjacentElement("afterend", nextCallout.cloneNode(!0));
        return
      }!nextCallout && currentCallout && currentCallout.remove()
    }
    updatePdpProductContext(html) {
      const pdpProductContext = html.querySelector("pdp-product-context");
      pdpProductContext && this.pdpProductContext && HTMLUpdateUtility.viewTransition(this.pdpProductContext, pdpProductContext, [])
    }
    updateUso(html) {
      const productUso = html.querySelector("product-uso");
      productUso && this.productUso && HTMLUpdateUtility.viewTransition(this.productUso, productUso, [])
    }
    updateProductGalleryFromHtml(html) {
      updateGalleryPromoText(html);
      const productGallery = Array.from(html.querySelectorAll("product-gallery")).find(el => !el.closest("t-custom-pack")) || null;
      productGallery && this.productGallery && this.productGallery.updateGallery(productGallery), updateVdayBadge(html)
    }
    updateYourCutSelector(html) {
      const newYourCutSelector = html.querySelector(".js-your-cut-selector"),
        currentYourCutSelector = this.yourCutSelector;
      newYourCutSelector && currentYourCutSelector && HTMLUpdateUtility.viewTransition(currentYourCutSelector, newYourCutSelector, [])
    }
    updateBelowPdpAppContent(html) {
      const oldBelowPdpAppContent = this.belowPdpAppContent,
        newBelowPdpAppContent = html.querySelector("below-pdp-app-content");
      newBelowPdpAppContent && oldBelowPdpAppContent && HTMLUpdateUtility.viewTransition(oldBelowPdpAppContent, newBelowPdpAppContent, [])
    }
    updateModalWrapper(html) {
      const modalWrapper = html.querySelector(".pdp-modal-wrapper");
      modalWrapper && this.modalWrapper && HTMLUpdateUtility.viewTransition(this.modalWrapper, modalWrapper, [])
    }
    updateVariantInputs(variantId) {
      this.querySelectorAll("form.js-product-form").forEach(productForm => {
        const input = productForm.querySelector('input[name="id"]');
        input.value = variantId ?? "", input.dispatchEvent(new Event("change", {
          bubbles: !0
        }))
      })
    }
    updateURL(url, variantId) {
      if (this.dataset.updateUrl === "false" || window.isMenuWithPdp === !0 || this.closest("menu-with-pdp") || this._isOosSubstituteSwap) return;
      const finalUrl = this.constructProductUrl(url);
      this.dataset.url = finalUrl;
      const params = new URLSearchParams;
      variantId && params.set("variant", variantId), this.dataset.optionsPoc === "true" && params.set("view", "pdp-options-poc");
      const liveStream = this.dataset.liveStream || new URLSearchParams(window.location.search).get("live_stream");
      liveStream && params.set("live_stream", liveStream);
      const search = params.toString();
      window.history.replaceState({}, "", `${finalUrl}${search?`?${search}`:""}`)
    }
    viewFullDetailsHref(baseHref) {
      if (!this.dataset.liveStream) return baseHref;
      const url = new URL(baseHref, window.location.origin);
      return url.searchParams.set("live_stream", this.dataset.liveStream), `${url.pathname}${url.search}`
    }
    prependLocalizedRoot(path) {
      const localizedRoot = window.Shopify?.routes?.root || "/",
        normalizedRoot = localizedRoot === "/" ? "" : localizedRoot.replace(/\/+$/, ""),
        normalizedPath = `/${String(path).replace(/^\/+/,"")}`;
      return !normalizedRoot || normalizedPath === normalizedRoot || normalizedPath.startsWith(`${normalizedRoot}/`) ? normalizedPath : `${normalizedRoot}${normalizedPath}`
    }
    constructProductUrl(url) {
      const normalizedPathname = window.location.pathname.replace(/\/+$/, ""),
        normalizedUrl = String(url).trim();
      if (normalizedUrl.includes("/products/")) return this.prependLocalizedRoot(normalizedUrl);
      if (normalizedPathname.includes("/products/")) {
        const pathParts = normalizedPathname.split("/"),
          productsIndex = pathParts.indexOf("products");
        return productsIndex !== -1 && productsIndex < pathParts.length - 1 ? `${pathParts.slice(0,productsIndex+1).join("/")}/${normalizedUrl}` : `${normalizedPathname.replace(/\/products\/[^\/]+$/,"")}/products/${normalizedUrl}`
      }
      return this.prependLocalizedRoot(`/products/${normalizedUrl}`)
    }
    updateUiFooter(html) {
      const uiFooter = html.querySelector(".js-liquid-pdp__ui-footer");
      uiFooter && this.uiFooter && HTMLUpdateUtility.viewTransition(this.uiFooter, uiFooter, [])
    }
    updateBxgy(html) {
      const bxgyWrapper = html.querySelector(".js-bxgy-wrapper");
      bxgyWrapper && this.bxgyWrapper && HTMLUpdateUtility.viewTransition(this.bxgyWrapper, bxgyWrapper, [])
    }
    updateSizeChartButton(html) {
      const sizeChartButton = html.querySelector(".js-size-chart-button-wrapper");
      sizeChartButton && this.sizeChartButton && HTMLUpdateUtility.viewTransition(this.sizeChartButton, sizeChartButton, [])
    }
    updateSizeChartModal(html) {
      const sizeChartModal = html.querySelector("size-chart-modal, size-chart-modal-tiles");
      sizeChartModal && this.sizeChartModal && HTMLUpdateUtility.viewTransition(this.sizeChartModal, sizeChartModal, [])
    }
    updateAvailableInTarget(html) {
      const availableInTarget = html.querySelector("available-in-target");
      availableInTarget && this.availableInTarget && HTMLUpdateUtility.viewTransition(this.availableInTarget, availableInTarget, [])
    }
    async updateOkendoReviews() {
      const okendoReviews = document.querySelector("okendo-reviews");
      okendoReviews && (await okendoReviews.updateReviews(), updateOkendoReviewsRecommendations())
    }
    updateRebuyRecommendations(html) {
      const rebuyRecommendations = document.querySelector("rebuy-recommendations"),
        productInfo = html?.querySelector("product-info") || this;
      rebuyRecommendations && (rebuyRecommendations.dataset.productId = productInfo.dataset.productId, rebuyRecommendations.dataset.hasProductFamily = productInfo.dataset.hasRecommendationProductFamily, rebuyRecommendations.dataset.productFamilyProductIds = productInfo.dataset.recommendationProductFamilyIds || "[]", rebuyRecommendations.fetchRecommendations())
    }
    updateProductDescription(html) {
      const productDescription = html.querySelector(".js-product-description");
      productDescription && this.productDescription && HTMLUpdateUtility.viewTransition(this.productDescription, productDescription, [])
    }
    updateCompleteTheLook(html) {
      const completeTheLook = html.querySelector(".js-complete-the-look");
      completeTheLook && this.completeTheLook && HTMLUpdateUtility.viewTransition(this.completeTheLook, completeTheLook, [])
    }
    updateStyleItWith(html) {
      const styleItWith = html.querySelector(".js-pdp-style-it-with");
      !styleItWith || !this.styleItWith || styleItWith.innerHTML !== this.styleItWith.innerHTML && HTMLUpdateUtility.viewTransition(this.styleItWith, styleItWith, [])
    }
    updateExpectedShipping(html) {
      const source = html.querySelector(".js-expected-shipping");
      if (!source || !this.expectedShipping) return;
      const expectedShipping = source.cloneNode(!0),
        nextBadge = getShipsFreeBadge(expectedShipping);
      carryOverShipsFreeBadge(this.expectedShipping, expectedShipping), HTMLUpdateUtility.viewTransition(this.expectedShipping, expectedShipping, [], [revealAnimatedNode]), animateShipsFreeBadge(this, nextBadge)
    }
    updateFullProductInfo(html) {
      const fullProductInfo = html.querySelector("product-info");
      fullProductInfo && HTMLUpdateUtility.viewTransition(this, fullProductInfo, [])
    }
    buildRequestUrlWithParams(url, optionValues, shouldFetchFullPage = !1, variantId, params = []) {
      const finalUrl = this.constructProductUrl(url);
      return !shouldFetchFullPage && params.push(`section_id=${this.sectionId}`), this.dataset.optionsPoc === "true" && params.push("view=pdp-options-poc"), optionValues.length && params.push(`option_values=${optionValues.join(",")}`), variantId && params.push(`variant=${variantId}`), this.dataset.isVdayLp === "true" && params.push("is_vday_lp=true"), `${finalUrl}?${params.join("&")}`
    }
    keepSize(productId) {
      let size = this.dataset.selectedSize;
      if (!size) return;
      let productFound = this.jsonData.packs_data_json.find(product => product.id === productId);
      if (productFound || (productFound = this.jsonData.singles_data_json.find(product => product.id === productId)), productFound || (productFound = this.jsonData.families_data_json.find(product => product.id === productId)), productFound || (productFound = this.jsonData.alternative_length_family_data_json.find(product => product.id === productId)), !productFound) return;
      const variantFound = productFound.variants.find(variant => variant.title === size);
      if (variantFound) return variantFound.id
    }
    updateProductPriceFromInputData(target) {
      if (!this.querySelector(".js-product-price")) return;
      const price = target.dataset.productPrice,
        compareAtPrice = target.dataset.compareAtPrice;
      this.dataset.productDiscount = this.calculateDiscount(price, compareAtPrice);
      const selectedPackSize = this.querySelector("product-pack-selector input:checked");
      if (selectedPackSize) {
        const packSize = Number(selectedPackSize.dataset.size),
          newPrice = this.toFixedTruncate(this.extractPrice(price) / packSize),
          decimalSeparator = this.detectDecimalSeparator(price);
        let formattedPrice = newPrice;
        decimalSeparator === "," && (formattedPrice = newPrice.replace(".", ","))
      }
    }
    updateProductPriceFromProductData(productFound) {
      if (!productFound?.price_ui) return;
      this.applyPriceUiData(productFound.price_ui, productFound.pack_size), this.isManualDiscountPriceUi(productFound.price_ui) && productFound.price_ui.exclude_all_sales !== !0 ? this.discountCode || this.insertDiscountCodeFromTemplate() || this.insertDiscountCodePlaceholder() : (this.discountCode?.remove(), this.removeDiscountCodePlaceholder()), this.productPriceBlock && (this.productPriceBlock.classList.toggle("pdp-product-price-wrapper--manual-discount-active", this.isManualDiscountPriceUi(productFound.price_ui)), this.productPriceBlock.classList.toggle("pdp-product-price-wrapper--deal-row-active", this.isDealRowPriceUi(productFound.price_ui)), this.productPriceBlock.innerHTML = this.buildProductPriceHtml(productFound.price_ui), this.updateSelectedClearanceFinalPrice(this.productPriceBlock)), this.updatePackPerItemPriceFromPriceUi(productFound.price_ui, productFound.pack_size), this.updateInsiderPriceFromPriceUi(productFound.price_ui), this.updatePendingManualDiscountCodePrice(productFound.price_ui), this.syncManualDiscountPriceUi()
    }
    updatePendingManualDiscountCodePrice(priceUi) {
      const manualDiscountCodeEl = this.discountCode;
      if (!manualDiscountCodeEl || manualDiscountCodeEl.dataset.applied === "true") return;
      const discountPercentage = Number(manualDiscountCodeEl.dataset.discountPercentage || 0),
        basePriceCents = Math.round(Number(priceUi?.product_price || 0) * 100);
      if (discountPercentage <= 0 || basePriceCents <= 0) return;
      const discountedCents = basePriceCents - Math.floor(basePriceCents * (discountPercentage / 100));
      this.updateManualDiscountCodePrices(this.formatProductMoneyWithoutTrailingZeros(discountedCents))
    }
    deferSectionRender(callback) {
      window.setTimeout(callback, 0)
    }
    applyPriceUiData(priceUi, packSizeOverride = null) {
      priceUi && (this.dataset.productPrice = priceUi.product_price, this.dataset.productCompareAtPrice = priceUi.compare_at_price, this.dataset.productPriceFormatted = priceUi.product_price_formatted, this.dataset.productCompareAtPriceFormatted = priceUi.compare_at_price_formatted, this.dataset.productDiscount = priceUi.discount_percentage, this.dataset.productClearance = priceUi.is_clearance, priceUi.select_tagged !== void 0 && (this.dataset.clearanceSelectTagged = String(priceUi.select_tagged)), priceUi.base_tagged !== void 0 && (this.dataset.clearanceBaseTagged = String(priceUi.base_tagged)), this.dataset.productFinalSale = priceUi.is_final_sale, this.dataset.isWeeklyDeal = priceUi.is_weekly_deal, this.dataset.pdpDiscountExcluded = priceUi.pdp_discount_excluded ? "true" : "false", this.syncPdpQuantitySelector(priceUi, packSizeOverride))
    }
    syncPdpQuantitySelector(priceUi = null, packSizeOverride = null) {
      const selector = this.pdpQuantitySelector;
      if (!selector) return;
      const isClearance = this.dataset.productClearance === "true",
        packSize = packSizeOverride || this.dataset.productPackSize,
        isSingle = !packSize || packSize === "Single",
        isClearanceSingle = isClearance && isSingle && !isClearanceTagModeSafe();
      selector.classList.toggle("pdp-quantity-selector--clearance", isClearanceSingle), selector.dataset.clearanceActive = isClearanceSingle ? "true" : "false", isSingle ? selector.style.removeProperty("display") : selector.style.setProperty("display", "none");
      const standardSelect = selector.querySelector("[data-standard-quantity-select]");
      standardSelect && (standardSelect.disabled = isClearanceSingle, isClearanceSingle ? standardSelect.removeAttribute("name") : standardSelect.setAttribute("name", "quantity"));
      const clearanceQuantity = selector.querySelector("[data-clearance-quantity-selector]");
      if (clearanceQuantity && (clearanceQuantity.hidden = !isClearanceSingle), selector.querySelectorAll("[data-clearance-quantity-input]").forEach(input => {
          input.disabled = !isClearanceSingle, isClearanceSingle ? input.setAttribute("name", "quantity") : input.removeAttribute("name")
        }), isClearanceSingle && !selector.querySelector("[data-clearance-quantity-input]:checked")) {
        const defaultInput = selector.querySelector('[data-clearance-quantity-input][value="1"]');
        defaultInput && (defaultInput.checked = !0)
      }
      this.updateClearanceQuantityPrices(priceUi, isClearanceSingle)
    }
    updateClearanceQuantityPrices(priceUi = null, shouldUpdateFinalPrice = !0) {
      const selector = this.pdpQuantitySelector,
        clearanceQuantity = selector?.querySelector("[data-clearance-quantity-selector]");
      if (!clearanceQuantity) return;
      const productPrice = Number(priceUi?.product_price || this.dataset.productPrice || 0),
        compareAtPrice = Number(priceUi?.compare_at_price || this.dataset.productCompareAtPrice || 0),
        productPriceCents = Math.round(productPrice * 100),
        compareAtPriceCents = Math.round(compareAtPrice * 100);
      let basePriceCents = Number.isFinite(compareAtPriceCents) && compareAtPriceCents > productPriceCents ? compareAtPriceCents : productPriceCents;
      if (!Number.isFinite(basePriceCents) || basePriceCents <= 0) return;
      const quantityLabel = clearanceQuantity.dataset.quantityLabel || "",
        priceTemplate = clearanceQuantity.dataset.priceTemplate || "__PRICE__";
      selector.querySelectorAll("[data-clearance-quantity-input]").forEach(input => {
        const discountPercentage = Number(input.dataset.discountPercentage || 0),
          discountAmountCents = discountPercentage > 0 ? Math.floor(basePriceCents * (discountPercentage / 100)) : 0,
          itemPriceCents = basePriceCents - discountAmountCents,
          formattedPrice = this.formatProductMoneyWithoutTrailingZeros(itemPriceCents),
          priceText = priceTemplate.replace("__PRICE__", formattedPrice),
          priceNode = input.nextElementSibling?.querySelector("[data-clearance-quantity-price]"),
          saveLabel = input.dataset.saveLabel || "";
        input.dataset.clearanceItemPrice = String(itemPriceCents), input.dataset.clearanceFormattedPrice = formattedPrice, input.dataset.clearanceFinalPriceValue = formattedPrice, input.dataset.clearanceFinalPriceSuffix = input.value === "1" ? "" : priceText.replace(formattedPrice, ""), priceNode && (priceNode.textContent = priceText), input.setAttribute("aria-label", `${quantityLabel} ${input.value}. ${priceText}${saveLabel?`. ${saveLabel}`:""}`)
      }), shouldUpdateFinalPrice && this.updateSelectedClearanceFinalPrice()
    }
    updateSelectedClearanceFinalPrice(priceBlock = this.productPriceBlock) {
      if (!this.isClearancePricedUi()) return;
      const finalPrice = priceBlock?.querySelector("[data-clearance-final-price]");
      if (!finalPrice) return;
      const selectedInput = this.pdpQuantitySelector?.querySelector("[data-clearance-quantity-input]:checked:not(:disabled)");
      let formattedPrice = selectedInput?.dataset.clearanceFinalPriceValue,
        formattedSuffix = selectedInput?.dataset.clearanceFinalPriceSuffix || "";
      if (!formattedPrice && isClearanceTagModeSafe()) {
        const baseCents = Math.round(Number(this.dataset.productPrice || 0) * 100),
          percentage = this.getClearanceDiscountPercentage();
        baseCents > 0 && percentage > 0 && (formattedPrice = this.formatProductMoneyWithoutTrailingZeros(baseCents - Math.floor(baseCents * percentage / 100)), formattedSuffix = "")
      }
      if (!formattedPrice) return;
      const finalPriceValue = finalPrice.querySelector("[data-clearance-final-price-value]"),
        finalPriceSuffix = finalPrice.querySelector("[data-clearance-final-price-suffix]");
      finalPriceValue ? finalPriceValue.textContent = formattedPrice : finalPrice.textContent = formattedPrice, finalPriceSuffix && (finalPriceSuffix.textContent = formattedSuffix)
    }
    getClearanceDiscountPercentage(priceUi = null, count = 0) {
      const readFlag = function(fromPriceUi, fromDataset) {
        return fromPriceUi != null ? fromPriceUi === !0 || fromPriceUi === "true" : fromDataset === "true"
      };
      return resolveClearanceDiscount({
        hasSelectTag: readFlag(priceUi?.select_tagged, this.dataset.clearanceSelectTagged),
        hasBaseTag: readFlag(priceUi?.base_tagged, this.dataset.clearanceBaseTagged),
        isClearance: readFlag(priceUi?.is_clearance, this.dataset.productClearance),
        count
      })
    }
    isClearancePricedUi(priceUi = null) {
      return priceUi?.is_clearance_priced !== void 0 && priceUi.is_clearance_priced !== null ? priceUi.is_clearance_priced === !0 || priceUi.is_clearance_priced === "true" : this.getClearanceDiscountPercentage(priceUi) > 0
    }
    isManualDiscountPriceUi(priceUi) {
      const isWeeklyDeal = priceUi.is_weekly_deal === !0 || priceUi.is_weekly_deal === "true",
        isClearance = priceUi.is_clearance === !0 || priceUi.is_clearance === "true";
      return isWeeklyDeal || isClearance || this.isClearancePricedUi(priceUi) || priceUi.pdp_discount_excluded ? !1 : Number(this.dataset.manualDiscountPercentage || 0) > 0
    }
    isSingleProductPackSize(packSize = this.dataset.productPackSize) {
      return (packSize == null || packSize === "" ? "Single" : String(packSize)) === "Single"
    }
    isDealRowPriceUi(priceUi) {
      return this.isManualDiscountPriceUi(priceUi) || priceUi.is_weekly_deal === !0 || priceUi.is_weekly_deal === "true" ? !1 : priceUi.has_promo_discount === !0 ? !0 : this.isClearancePricedUi(priceUi)
    }
    buildProductPriceHtml(priceUi) {
      if (!priceUi) return "";
      if (this.isManualDiscountPriceUi(priceUi)) {
        const parts = [];
        return priceUi.has_compare_at_row && (parts.push(`<span class="visually-hidden">${getPdpTranslation("regular_price","Regular price")}</span>`), parts.push(`<s>${priceUi.compare_at_price_formatted||""}</s>`)), parts.push(`<span class="visually-hidden">${getPdpTranslation("price_label","Price")}</span>`), parts.push(`<span>${priceUi.product_price_formatted||""}</span>`), `<div class="pdp-product-price-inner">${parts.join("")}</div>`
      }
      const firstRowParts = [],
        secondRowParts = [],
        isWeeklyDeal = priceUi.is_weekly_deal === !0 || priceUi.is_weekly_deal === "true",
        isClearanceRow = !isWeeklyDeal && this.isClearancePricedUi(priceUi);
      if (isWeeklyDeal) {
        const comparePrice = priceUi.has_compare_at_row ? priceUi.compare_at_price_formatted || "" : priceUi.product_price_formatted || "";
        firstRowParts.push(`<span class="visually-hidden">${getPdpTranslation("regular_price","Regular price")}</span>`, `<s>${comparePrice}</s>`, `<span class="visually-hidden">${getPdpTranslation("discounted_price","Discounted price")}</span>`, `<span class="pdp-product-price-final">${priceUi.discounted_price_formatted||""}</span>`, '<span class="pdp-product-price-flash-icon" aria-hidden="true">\u26A1</span>', `<span class="visually-hidden">${getPdpTranslation("flash_deal","\u26A1 Flash Deal")}</span>`)
      } else if (this.isDealRowPriceUi(priceUi)) {
        firstRowParts.push(`<span class="visually-hidden">${getPdpTranslation("regular_price","Regular price")}</span>`);
        const regularPrice = isClearanceRow && priceUi.has_compare_at_row !== !0 ? priceUi.product_price_formatted || "" : priceUi.compare_at_price_formatted || "";
        if (firstRowParts.push(`<s>${regularPrice}</s>`), priceUi.has_compare_at_row && !isClearanceRow && (firstRowParts.push(`<span class="visually-hidden">${getPdpTranslation("discounted_price","Discounted price")}</span>`), firstRowParts.push(`<span>${priceUi.product_price_formatted||""}</span>`)), secondRowParts.push(`<span class="visually-hidden">${getPdpTranslation("discounted_price","Discounted price")}</span>`), isClearanceRow) {
          const clearancePrice = priceUi.clearance_discounted_price_formatted || priceUi.product_price_formatted || "";
          secondRowParts.push(`<span class="pdp-product-price-final" data-clearance-final-price><span data-clearance-final-price-value>${clearancePrice}</span><span class="pdp-product-price-final__suffix" data-clearance-final-price-suffix></span></span>`), secondRowParts.push(`<span class="pdp-product-price-promo-name">${getPdpTranslation("we_made_too_much","\u{1F525} We Made Too Much")}</span>`)
        } else {
          secondRowParts.push(`<span class="pdp-product-price-final">${priceUi.discounted_price_formatted||""}</span>`);
          const promoLabel = this.buildPromoLabelHtml(priceUi);
          promoLabel && secondRowParts.push(promoLabel)
        }
      } else if (priceUi.has_compare_at_row) {
        firstRowParts.push(`<span class="visually-hidden">${getPdpTranslation("regular_price","Regular price")}</span>`), firstRowParts.push(`<s>${priceUi.compare_at_price_formatted||""}</s>`), firstRowParts.push(`<span class="visually-hidden">${getPdpTranslation("discounted_price","Discounted price")}</span>`);
        const basePriceClass = Number(priceUi.promo_discount_percentage || 0) === 0 ? ' class="pdp-product-price-final"' : "";
        firstRowParts.push(`<span${basePriceClass}>${priceUi.product_price_formatted||""}</span>`)
      } else firstRowParts.push(`<span class="visually-hidden">${getPdpTranslation("price_label","Price")}</span>`), firstRowParts.push(`<span>${priceUi.product_price_formatted||""}</span>`);
      let html = `<div class="pdp-product-price-inner">${firstRowParts.join("")}</div>`;
      return secondRowParts.length && (html += `<div class="pdp-product-price-inner">${secondRowParts.join("")}</div>`), html
    }
    updatePackPerItemPriceFromPriceUi(priceUi, packSizeOverride = null) {
      if (!priceUi) return;
      const manualDiscountCodeEl = this.discountCode,
        isManualDiscountPending = manualDiscountCodeEl ? manualDiscountCodeEl.dataset.applied !== "true" : this.isManualDiscountPriceUi(priceUi) && this.dataset.couponAlreadyApplied !== "true";
      let price;
      this.isClearancePricedUi(priceUi) && priceUi.clearance_discounted_price != null ? price = priceUi.clearance_discounted_price : !isManualDiscountPending && (priceUi.is_weekly_deal || priceUi.has_promo_discount) ? price = priceUi.discounted_price : price = priceUi.product_price;
      const priceCents = Math.round(Number(price || 0) * 100);
      this.updatePackPerItemPrice(priceCents, packSizeOverride)
    }
    buildPromoLabelHtml(priceUi) {
      if (!priceUi) return "";
      if (priceUi.is_weekly_deal) return `<span class="pdp-product-price-promo-name">${priceUi.weekly_deal_ends_in_html?.trim()||getPdpTranslation("flash_deal","\u26A1 Flash Deal")}</span>`;
      if (priceUi.is_clearance || !priceUi.has_promo_discount || !priceUi.active_promo_holiday_name) return "";
      const promoEndsIn = priceUi.promo_ends_in_html ? ` ${priceUi.promo_ends_in_html}` : "";
      return `<span class="pdp-product-price-promo-name">${priceUi.active_promo_holiday_name}${promoEndsIn}</span>`
    }
    syncManualDiscountPriceUi() {
      if (this.dataset.pdpDiscountExcluded === "true") return;
      const discountCode = this.discountCode;
      if (!discountCode || discountCode.dataset.applied !== "true") return;
      const discountPercentage = Number(discountCode.dataset.discountPercentage || 0);
      discountPercentage <= 0 || this.applyManualDiscountPriceUi(discountPercentage)
    }
    applyManualDiscountPriceUi(discountPercentage) {
      const appliedDiscountPercentage = Number(discountPercentage || 0),
        productPrice = Number(this.dataset.productPrice || 0);
      if (!this.productPriceBlock || appliedDiscountPercentage <= 0 || productPrice <= 0 || this.dataset.pdpDiscountExcluded === "true" || this.dataset.productClearance === "true" || this.dataset.isWeeklyDeal === "true") return;
      this.productPriceBlock.classList.add("pdp-product-price-wrapper--manual-discount-active");
      const productPriceCents = Math.round(productPrice * 100),
        manualDiscountAmountCents = Math.floor(productPriceCents * (appliedDiscountPercentage / 100)),
        manualDiscountedPriceCents = productPriceCents - manualDiscountAmountCents,
        compareAtPrice = Number(this.dataset.productCompareAtPrice || 0),
        compareAtPriceFormatted = this.dataset.productCompareAtPriceFormatted || "",
        productPriceFormatted = this.dataset.productPriceFormatted || this.formatProductMoneyWithoutTrailingZeros(productPriceCents),
        manualDiscountedPriceFormatted = this.formatProductMoneyWithoutTrailingZeros(manualDiscountedPriceCents),
        basePriceHtml = compareAtPrice > productPrice ? `
        <div class="pdp-product-price-inner">
          <span class="visually-hidden">${getPdpTranslation("regular_price","Regular price")}</span>
          <s>${compareAtPriceFormatted}</s>
          <span class="visually-hidden">${getPdpTranslation("price_label","Price")}</span>
          <span>${productPriceFormatted}</span>
        </div>
      ` : `
        <div class="pdp-product-price-inner">
          <span class="visually-hidden">${getPdpTranslation("price_label","Price")}</span>
          <span>${productPriceFormatted}</span>
        </div>
      `;
      this.productPriceBlock.innerHTML = basePriceHtml, this.updateManualDiscountCodePrices(manualDiscountedPriceFormatted), this.updateManualDiscountDependentPriceUi(appliedDiscountPercentage)
    }
    updateManualDiscountCodePrices(formattedPrice) {
      this.discountCode?.querySelectorAll(".js-discount-code-price").forEach(priceEl => {
        priceEl.textContent = formattedPrice
      })
    }
    updateManualDiscountDependentPriceUi(discountPercentage) {
      const appliedDiscountPercentage = Number(discountPercentage || 0);
      if (this.dataset.pdpDiscountExcluded === "true" || appliedDiscountPercentage <= 0 || this.dataset.productClearance === "true" || this.dataset.isWeeklyDeal === "true") return;
      const productPriceCents = Math.round(Number(this.dataset.productPrice || 0) * 100);
      if (productPriceCents > 0) {
        const manualDiscountedPriceCents = this.getDiscountedPriceCents(productPriceCents, appliedDiscountPercentage);
        this.updatePackPerItemPrice(manualDiscountedPriceCents), this.updateInsiderPrice(manualDiscountedPriceCents)
      }
      this.updatePackSavingAmounts(appliedDiscountPercentage), this.refreshUpgradeBarPpi(appliedDiscountPercentage)
    }
    refreshUpgradeBarPpi(discountPercentage) {
      const bar = this.querySelector("[data-upgrade-bar]");
      if (!bar) return;
      const ppiEl = bar.querySelector("[data-upgrade-bar-ppi]");
      if (!ppiEl) return;
      const basePriceCents = Number(bar.dataset.upgradeBasePriceCents || 0),
        packSize = Number(bar.dataset.upgradePackSize || 0);
      if (!Number.isFinite(basePriceCents) || basePriceCents <= 0 || !Number.isFinite(packSize) || packSize <= 0) return;
      const appliedDiscountPercentage = Number(discountPercentage || 0),
        discountedCents = appliedDiscountPercentage > 0 ? this.getDiscountedPriceCents(basePriceCents, appliedDiscountPercentage) : basePriceCents,
        perItemCents = Math.floor(discountedCents / packSize),
        perItemLabel = bar.dataset.perItemLabel || "/item";
      ppiEl.textContent = `Just ${this.formatProductMoneyWithoutTrailingZeros(perItemCents)}${perItemLabel}`
    }
    getPackSizeNumber(packSizeValue) {
      if (packSizeValue === "Single") return 1;
      const normalizedPackSize = `${packSizeValue||""}`.replace("-Pack", ""),
        packSizeNumber = Number(normalizedPackSize);
      return Number.isFinite(packSizeNumber) ? packSizeNumber : 0
    }
    updatePackPerItemPrice(discountedPriceCents, packSizeOverride = null) {
      const selectedPackSize = this.packSelectors?.querySelector("input:checked"),
        packSizeValue = packSizeOverride != null && packSizeOverride !== "" ? packSizeOverride : selectedPackSize?.dataset.size ?? this.dataset.productPackSize,
        packSize = this.getPackSizeNumber(packSizeValue),
        visiblePerItemPrices = this.querySelectorAll(".pdp-price-and-discount__per-item-price"),
        priceCents = Number(discountedPriceCents || 0);
      if (packSize <= 1 || priceCents <= 0) {
        visiblePerItemPrices.forEach(perItemPrice => {
          const perItemPriceValue = perItemPrice.querySelector("[data-per-item-price-value]");
          perItemPriceValue ? perItemPriceValue.textContent = "" : perItemPrice.textContent = "", perItemPrice.hidden = !0
        });
        return
      }
      const perItemLabel = visiblePerItemPrices[0]?.dataset.perItemLabel || this.packSelectors?.dataset.perItemLabel || "/item",
        perItemPriceCents = Math.floor(priceCents / packSize),
        perItemPriceText = this.formatProductMoneyWithoutTrailingZeros(perItemPriceCents);
      visiblePerItemPrices.forEach(perItemPrice => {
        const perItemPriceValue = perItemPrice.querySelector("[data-per-item-price-value]"),
          perItemLabelElement = perItemPrice.querySelector(".pdp-price-and-discount__per-item-label");
        perItemPriceValue && perItemLabelElement ? (perItemPriceValue.textContent = perItemPriceText, perItemLabelElement.textContent = perItemLabel) : perItemPrice.textContent = `${perItemPriceText}${perItemLabel}`, perItemPrice.hidden = !1
      })
    }
    updatePackSavingAmounts(discountPercentage) {
      const packSelector = this.packSelectors;
      packSelector && packSelector.querySelectorAll(".liquid-pdp__pack-selector-buttons input[data-product-price-cents]").forEach(input => {
        if (input.classList.contains("js-is-clearance")) return;
        const label = input.closest("label");
        if (!label) return;
        const productPriceCents = Number(input.dataset.productPriceCents || 0),
          compareAtPriceCents = Number(input.dataset.productCompareAtPriceCents || 0);
        if (productPriceCents <= 0 || compareAtPriceCents <= 0) return;
        const discountedPriceCents = this.getDiscountedPriceCents(productPriceCents, discountPercentage),
          savingCents = Math.max(compareAtPriceCents - discountedPriceCents, 0);
        if (savingCents <= 0) return;
        let savingAmount = label.querySelector(".liquid-pdp__pack-selector-buttons__saving-amount");
        if (!savingAmount) {
          if (!["USD", "GBP", "AUD", "EUR"].includes(this.dataset.currencyCode)) return;
          savingAmount = document.createElement("small"), savingAmount.className = "liquid-pdp__pack-selector-buttons__saving-amount";
          const loadingSpinner = label.querySelector(".loading__spinner");
          loadingSpinner ? loadingSpinner.before(savingAmount) : label.append(savingAmount)
        }
        const roundedSavingCents = Math.floor(savingCents / 100) * 100,
          saveLabel = packSelector.dataset.saveLabel || getPdpTranslation("save", "Save");
        savingAmount.textContent = `${saveLabel} ${this.formatProductMoneyWithoutTrailingZeros(roundedSavingCents)}`
      })
    }
    updateInsiderPriceFromPriceUi(priceUi) {
      if (!priceUi) return;
      const price = this.isClearancePricedUi(priceUi) && priceUi.clearance_discounted_price != null ? priceUi.clearance_discounted_price : priceUi.discounted_price;
      this.updateInsiderPrice(Math.round(Number(price || 0) * 100))
    }
    updateInsiderPrice(discountedPriceCents) {
      const insiderWrapper = this.querySelector(".js-insider-club-upsell"),
        insiderPrice = insiderWrapper?.querySelector(".js-insiders-price");
      if (!insiderWrapper || !insiderPrice || discountedPriceCents <= 0) return;
      const membershipDiscountMultiplier = Number(insiderWrapper.dataset.membershipDiscountMultiplier || 0);
      if (membershipDiscountMultiplier <= 0) return;
      const compareAtPrice = insiderPrice.querySelector(".liquid-pdp__insider-prices__compare-at-price"),
        discountPrice = insiderPrice.querySelector(".liquid-pdp__insider-discount-price"),
        membershipPriceCents = Math.round(discountedPriceCents * membershipDiscountMultiplier);
      compareAtPrice && (compareAtPrice.textContent = this.formatProductMoneyWithoutTrailingZeros(discountedPriceCents)), discountPrice && (discountPrice.textContent = this.formatProductMoneyWithoutTrailingZeros(membershipPriceCents))
    }
    getDiscountedPriceCents(priceCents, discountPercentage) {
      const discountAmountCents = Math.floor(priceCents * (Number(discountPercentage || 0) / 100));
      return priceCents - discountAmountCents
    }
    calculateDiscount(price, compareAtPrice) {
      const priceValue = this.extractPrice(price),
        compareAtPriceValue = this.extractPrice(compareAtPrice);
      return Math.round((compareAtPriceValue - priceValue) / compareAtPriceValue * 100)
    }
    extractPrice(priceString) {
      let standardized = priceString.replace(/[^\d,.-]/g, "");
      const lastComma = standardized.lastIndexOf(","),
        lastDot = standardized.lastIndexOf(".");
      return lastComma > lastDot ? (standardized = standardized.replace(/\./g, ""), standardized = standardized.replace(",", ".")) : lastDot > lastComma && (standardized = standardized.replace(/,/g, "")), parseFloat(standardized)
    }
    addSpaceToPrice(priceString) {
      if (!priceString || typeof priceString != "string") return priceString;
      const multiCharMatch = priceString.match(/^([A-Z]{2,3})(\$)/i);
      if (multiCharMatch) {
        const countryCode = multiCharMatch[1],
          symbol = multiCharMatch[2],
          remainingString = priceString.slice(countryCode.length + symbol.length);
        return priceString.includes(`${countryCode} ${symbol}`) ? priceString : `${countryCode} ${symbol}${remainingString}`
      }
      return priceString
    }
    formatProductMoney(cents) {
      const amountInCents = Number(cents);
      if (!Number.isFinite(amountInCents)) return "";
      const locale = window.theme?.locale || `${this.dataset.locale||"en"}-${this.dataset.country||"US"}`,
        currencyCode = this.dataset.currencyCode || "USD";
      try {
        return this.addSpaceToPrice(new Intl.NumberFormat(locale, {
          style: "currency",
          currency: currencyCode
        }).format(amountInCents / 100))
      } catch {
        return window.Shopify?.formatMoney ? this.addSpaceToPrice(window.Shopify.formatMoney(amountInCents)) : `${this.symbol||"$"}${(amountInCents/100).toFixed(2)}`
      }
    }
    formatProductMoneyWithoutTrailingZeros(cents) {
      return this.formatProductMoney(cents).replace(/([.,])00(?!\d)/, "")
    }
    detectDecimalSeparator(priceString) {
      const cleanStr = priceString.replace(/[^\d,.]/g, "");
      for (let i = cleanStr.length - 1; i >= 0; i--) {
        const char = cleanStr[i];
        if (char === "," || char === ".") {
          const nextChars = cleanStr.slice(i + 1);
          return /^\d{2}$/.test(nextChars) ? char : "unknown"
        }
      }
      return /[€£]/.test(priceString) ? "," : "."
    }
    showFreeShippingBadge(price) {
      const freeShippingThreshold = parseFloat(this.dataset.freeShippingThreshold || 0);
      return this.dataset.country === "US" && price >= freeShippingThreshold
    }
    sendDataLayerInfo() {
      const packSize = this.dataset.productPackSize,
        pdpType = this.dataset.pdpType;
      let cartSource;
      pdpType === "popup" ? cartSource = "Quick View" : cartSource = packSize === "Single" ? "PDP Singles" : "PDP Curated Pack", window.dataLayer = window.dataLayer || [], dataLayer.push({
        ecommerce: null
      }), window.dataLayer.push({
        event: "view_item",
        cart_source: cartSource,
        ...window.intelligemsMeta,
        membership_status: this.dataset.membershipStatus,
        userId: this.dataset.customerId || null,
        page_type: "Product Detail Page",
        color_pack: this.dataset.colorPack,
        login_status: this.dataset.loginStatus,
        pdp_type: this.dataset.pdpType,
        pack_quantity: this.dataset.packQuantity,
        ecommerce: {
          currency: this.dataset.ecommerceCurrency,
          value: Number(this.dataset.productPrice),
          items: [{
            item_id: Number(this.dataset.productId),
            cart_source: cartSource,
            item_name: this.dataset.productTitle,
            coupon: "",
            discount: Number(this.dataset.productDiscount),
            index: 1,
            item_brand: this.dataset.productBrand,
            item_category: this.dataset.productCategory,
            item_category2: this.dataset.productCategory2,
            item_category3: Number(this.dataset.productCategory3),
            item_category4: this.dataset.selectedSize,
            item_category5: this.dataset.productCategory5,
            item_list_id: "",
            item_list_name: "",
            item_variant: this.dataset.colorPack,
            price: Number(this.dataset.productPrice),
            quantity: 1,
            style_number: this.dataset.styleNumber ? this.dataset.styleNumber : "",
            sku_id: this.dataset.sku ? this.dataset.sku : "",
            variant_id: this.dataset.variantId ? this.dataset.variantId : ""
          }]
        }
      })
    }
    toFixedTruncate(value, decimals = 2) {
      const factor = 10 ** decimals;
      return (Math.trunc(value * factor) / factor).toFixed(decimals)
    }
    updateStyleSelectionWithJs(target) {
      const selectedLabel = target.closest("label");
      if (!selectedLabel) return;
      const selectedStyleText = selectedLabel.querySelector("span").textContent,
        closestProductStyle = target.closest("product-style");
      if (!closestProductStyle) return;
      const styleTitle = closestProductStyle.querySelector(".liquid-pdp__style-toggle-label strong, h3 strong");
      styleTitle && (styleTitle.textContent = selectedStyleText)
    }
    updateBelowAtcModals(html) {
      const belowAtcModals = html.querySelector(".below-a2c-modals");
      belowAtcModals && this.belowAtcModals && HTMLUpdateUtility.viewTransition(this.belowAtcModals, belowAtcModals, [])
    }
    get sectionId() {
      return this.dataset.originalSection || this.dataset.section
    }
    getProductById(productId) {
      let productFound = this.jsonData.packs_data_json.find(product => product.id === productId);
      return productFound || (productFound = this.jsonData.singles_data_json.find(product => product.id === productId)), productFound || (productFound = this.jsonData.families_data_json.find(product => product.id === productId)), productFound || (productFound = this.jsonData.alternative_length_family_data_json.find(product => product.id === productId)), productFound || null
    }
    getProductByHandle(productUrl) {
      const productHandle = String(productUrl || "").split("?")[0].replace(/\/$/, "").split("/").pop();
      if (!productHandle) return null;
      const productCollections = [this.jsonData.packs_data_json, this.jsonData.singles_data_json, this.jsonData.families_data_json, this.jsonData.alternative_length_family_data_json];
      for (const collection of productCollections) {
        const productFound = collection?.find(product => product.handle === productHandle);
        if (productFound) return productFound
      }
      return null
    }
    get variantSelectors() {
      return this.querySelector("variant-selects")
    }
    get productColors() {
      return this.querySelector("product-colors")
    }
    get productFamily() {
      return this.querySelector("product-style.family-selector")
    }
    get productFabric() {
      return this.querySelector("product-style.fabric-selector")
    }
    get productType() {
      return this.querySelector("product-type-selector")
    }
    get packSelectors() {
      return this.querySelector("product-pack-selector")
    }
    get packProgress() {
      return this.querySelector(".pack-progress")
    }
    get productTitle() {
      return this.querySelector(".js-product-title")
    }
    get productDescriptionVariety() {
      return this.querySelector(".js-product-description-variety")
    }
    get productStarRating() {
      return this.querySelector(".js-product-star-rating")
    }
    get productPrice() {
      return this.querySelector(".js-product-price")
    }
    get yourCutSelector() {
      return this.querySelector(".js-your-cut-selector")
    }
    get productForm() {
      return this.querySelector("product-form")
    }
    get collapsibleWrapper() {
      return this.querySelector(".liquid-pdp__collapsible-wrapper")
    }
    get afterpay() {
      return this.querySelector(".afterpay-widget")
    }
    get promoCountdownCallout() {
      return this.querySelector(".promo-countdown-callout--pdp")
    }
    get productGallery() {
      return Array.from(this.querySelectorAll("product-gallery")).find(el => !el.closest("t-custom-pack")) || null
    }
    get jsonData() {
      const jsonDataContext = this.querySelector(".js-pdp-product-context-json");
      return jsonDataContext ? JSON.parse(jsonDataContext.textContent) : null
    }
    get selectedSize() {
      return Array.from(this.querySelectorAll("variant-selects input:checked")).map(input => input.value).join(" / ") || null
    }
    get selectedPackSize() {
      return this.querySelector("product-pack-selector input:checked")?.dataset.size || null
    }
    get insidersPrice() {
      return this.querySelector(".js-insiders-price")
    }
    get belowPdpAppContent() {
      return document.querySelector("below-pdp-app-content")
    }
    get modalWrapper() {
      return this.querySelector(".pdp-modal-wrapper")
    }
    get sizeChart() {
      return document.querySelector("#modal-size-chart")
    }
    get pdpProductContext() {
      return this.querySelector("pdp-product-context")
    }
    get productUso() {
      return this.querySelector("product-uso")
    }
    get uiFooter() {
      return this.querySelector(".js-liquid-pdp__ui-footer")
    }
    get bxgyPrice() {
      return this.querySelector(".js-bxgy-price")
    }
    get bxgyWrapper() {
      return this.querySelector(".js-bxgy-wrapper")
    }
    get sizeChartButton() {
      return this.querySelector(".js-size-chart-button-wrapper")
    }
    get sizeChartModal() {
      return this.querySelector("size-chart-modal, size-chart-modal-tiles")
    }
    get availableInTarget() {
      return this.querySelector("available-in-target")
    }
    get productDescription() {
      return this.querySelector(".js-product-description")
    }
    get productPriceBlock() {
      return this.querySelector(".pdp-product-price-wrapper")
    }
    get pdpQuantitySelector() {
      return this.querySelector("pdp-quantity-selector")
    }
    get discountCode() {
      return this.querySelector("manual-discount-code")
    }
    get bundleBuilderQuantitySelector() {
      return this.querySelector("bundle-builder-quantity-selector")
    }
    get belowAtcModals() {
      return this.querySelector(".below-a2c-modals")
    }
    get completeTheLook() {
      return this.querySelector(".js-complete-the-look")
    }
    get styleItWith() {
      return this.querySelector(".js-pdp-style-it-with")
    }
    get expectedShipping() {
      return this.querySelector(".js-expected-shipping")
    }
    openBxgyPopup() {
      const modal = document.querySelector("image-modal");
      modal && (modal.querySelector(".js-image").src = this.bxgyWrapper.dataset.popupImage, modal.querySelector(".js-image").alt = this.bxgyWrapper.dataset.popupImageAlt || "", modal.querySelector(".js-image-link").href = this.bxgyWrapper.dataset.popupLink, modal.querySelector(".js-image-link").dataset.closePopup = this.bxgyWrapper.dataset.closePopup, modal.openImageModal())
    }
    showOosSubstituteBubble(text) {
      const bubble = this.querySelector(".liquid-pdp__oos-substitute-bubble__text");
      bubble && (bubble.textContent = text || ""), this.dataset.oosSubstituteActive === "true" ? (this.dataset.oosSubstituteActive = "false", requestAnimationFrame(() => this.dataset.oosSubstituteActive = "true")) : this.dataset.oosSubstituteActive = "true"
    }
    hideOosSubstituteBubble() {
      this._isOosSubstituteSwap = !1, this.dataset.oosSubstituteActive === "true" && (this.dataset.oosSubstituteActive = "false")
    }
    setupPayLaterModal() {
      this.addEventListener("click", event => {
        if (!event.target.closest(".pay-later-wrapper.js-modal-trigger")) return;
        event.preventDefault();
        const dynamicModal = document.querySelector("dynamic-modal");
        if (!dynamicModal) {
          console.warn("Dynamic modal element not found");
          return
        }
        dynamicModal.renderDynamicModalIframe({
          modalId: "afterpay-modal",
          iframeUrl: "https://static.afterpay.com/modal/en_US.html",
          iframeHeight: "800",
          iframeWidth: "400",
          iframeHeightMobile: "800",
          iframeWidthMobile: "400"
        })
      })
    }
    isCustomPackEligible() {
      return this.closest("quick-modal") ? !1 : !!this.dataset.bundleProductHandle
    }
    get isBundleMode() {
      return this.dataset.bundleMode === "true"
    }
    get bundleLimit() {
      return Number(this.dataset.bundleMaxItems || 6)
    }
    initializeBundleState() {
      this.isCustomPackEligible() && (this.bundleSelections = Array.isArray(this.bundleSelections) ? this.bundleSelections : [], this.updateBundleModeUi())
    }
    revealTCustomPack(packColorsRaw) {
      if (!this.isCustomPackEligible()) return;
      this.preFillBundleFromPack(packColorsRaw);
      const wrapper = this.querySelector(".t-custom-pack-wrapper");
      wrapper && (typeof this.enterBundleMode == "function" && this.enterBundleMode(), wrapper.scrollIntoView({
        behavior: "smooth",
        block: "center"
      }))
    }
    revealTCustomPackEmpty() {
      if (!this.isCustomPackEligible()) return;
      this.bundleSelections = [];
      const tcp = this.querySelector("t-custom-pack");
      tcp && (tcp.slotStyles = [], typeof tcp.renderSlots == "function" && tcp.renderSlots());
      const wrapper = this.querySelector(".t-custom-pack-wrapper");
      wrapper && (typeof this.enterBundleMode == "function" && this.enterBundleMode(), wrapper.scrollIntoView({
        behavior: "smooth",
        block: "center"
      }))
    }
    preFillBundleFromPack(explicitColorsRaw) {
      if (!this.isCustomPackEligible()) return !1;
      try {
        let colorsRaw = (explicitColorsRaw || "").trim();
        if (!colorsRaw && (colorsRaw = this.querySelector(".liquid-pdp__product-colors-heading [data-color-list]")?.dataset.colorList?.trim() || "", !colorsRaw)) return !1;
        const packSizeRaw = this.dataset.productPackSize,
          packSize = parseInt(packSizeRaw, 10);
        if (!packSize) return !1;
        const mainVariantSelects = Array.from(this.querySelectorAll("variant-selects")).find(el => !el.closest("t-custom-pack") && el.style.display !== "none"),
          selectedSize = mainVariantSelects ? Array.from(mainVariantSelects.querySelectorAll("input:checked")).map(input => input.value).join(" / ") : "",
          singles = this.jsonData?.singles_data_json;
        if (!Array.isArray(singles) || !singles.length) return !1;
        const tcp = this.querySelector("t-custom-pack");
        if (!tcp) return !1;
        const colorCounts = this.parsePackColorList(colorsRaw, packSize),
          swatchInputs = Array.from(tcp.querySelectorAll("input[data-color-list]"));
        if (!swatchInputs.length) return !1;
        const findSwatch = color => {
            const target = color.toLowerCase().trim();
            return swatchInputs.find(input => (input.dataset.colorList || "").toLowerCase().trim() === target)
          },
          existingSelections = Array.isArray(this.bundleSelections) ? this.bundleSelections : [],
          selections = [],
          slotStyles = [];
        for (const {
            color,
            count
          }
          of colorCounts) {
          const swatchInput = findSwatch(color);
          if (!swatchInput) continue;
          const handle = swatchInput.value,
            single = singles.find(p => p.handle === handle);
          if (!single) continue;
          const swatchBg = swatchInput.closest(".liquid-pdp__product-color-swatch")?.querySelector(".color")?.style.background || "";
          for (let i = 0; i < count; i++) {
            const slotIndex = selections.length,
              targetSize = existingSelections[slotIndex]?.title || "" || selectedSize,
              variant = targetSize ? single.variants.find(v => v.title === targetSize) : null,
              selection = variant ? {
                id: variant.id,
                title: variant.title,
                color,
                handle
              } : {
                id: null,
                title: "",
                color,
                handle
              };
            selections.push(selection), slotStyles.push(swatchBg)
          }
        }
        return selections.length ? (this.bundleSelections = selections, tcp.slotStyles = slotStyles, typeof this.updateBundleModeUi == "function" && this.updateBundleModeUi(), typeof tcp.renderSlots == "function" && tcp.renderSlots(), !0) : !1
      } catch (error) {
        return console.error("%c preFillBundleFromPack threw", "color: limegreen; font-weight: bold;", error), !1
      }
    }
    parsePackColorList(raw, packSize) {
      const items = (raw || "").split(",").map(s => s.trim()).filter(Boolean);
      return items.length ? items.length === 1 ? [{
        color: items[0],
        count: packSize
      }] : items.map(item => {
        const match = item.match(/^(\d+)\s*x\s+(.+)$/i);
        if (match) {
          const count = parseInt(match[1], 10);
          return {
            color: match[2].trim(),
            count: count > 0 ? count : 1
          }
        }
        return {
          color: item,
          count: 1
        }
      }).filter(entry => entry.color) : []
    }
    handlePackSizeChangeWithCustomPack(target, targetSize) {
      if (!this.isCustomPackEligible()) return;
      const {
        productUrl,
        variantId,
        label
      } = this.getPackSizeChangeContext(target);
      if (!productUrl) return;
      const targetSizeNum = Number(targetSize) || 0;
      if (targetSizeNum > 0) {
        const existing = Array.isArray(this.bundleSelections) ? this.bundleSelections : [];
        if (existing.length > targetSizeNum) {
          this.bundleSelections = existing.slice(0, targetSizeNum);
          const tcp = this.querySelector("t-custom-pack");
          tcp && Array.isArray(tcp.slotStyles) && (tcp.slotStyles = tcp.slotStyles.slice(0, targetSizeNum))
        }
      }
      this.deferSectionRender(() => {
        const updateCallback = this.handleDataUpdateBig(productUrl, "", label, null, {
          useFirstImageForPacks: !0
        });
        this.renderProductInfo({
          requestUrl: this.buildRequestUrlWithParams(productUrl, [], !1, variantId),
          callback: updateCallback
        })
      })
    }
    updateTCustomPackWrapper(html) {
      if (!this.isCustomPackEligible()) return;
      const fromHtml = html.querySelector(".t-custom-pack-wrapper"),
        current = this.querySelector(".t-custom-pack-wrapper");
      !fromHtml || !current || (this.isBundleMode && fromHtml.classList.add("t-custom-pack-wrapper--shown"), HTMLUpdateUtility.viewTransition(current, fromHtml, []))
    }
    getBundleSelections() {
      return Array.isArray(this.bundleSelections) || (this.bundleSelections = []), this.bundleSelections
    }
    getBundleSelectionCount() {
      return this.getBundleSelections().length
    }
    isBundleReady() {
      const selections = this.getBundleSelections();
      return selections.length !== this.bundleLimit || this.hasBundleFamilyMismatch() ? !1 : selections.every(s => !Number.isFinite(Number(s?.id)) || Number(s.id) <= 0 ? !1 : this.isSelectionAvailable(s))
    }
    hasBundleFamilyMismatch() {
      const selections = this.getBundleSelections();
      if (!selections.length) return !1;
      const singles = this.jsonData?.singles_data_json;
      if (!Array.isArray(singles) || !singles.length) return !1;
      const familyHandles = singles.map(p => p.handle);
      return selections.some(s => s?.handle && !familyHandles.includes(s.handle))
    }
    isBundleRenderInFlight() {
      return this.querySelector("product-form")?.classList.contains("loading") === !0
    }
    isSelectionAvailable(selection) {
      if (!selection || !Number.isFinite(Number(selection.id)) || Number(selection.id) <= 0) return !1;
      const singles = this.jsonData?.singles_data_json;
      if (!Array.isArray(singles)) return !0;
      const single = selection.handle && singles.find(p => p.handle === selection.handle) || singles.find(p => p.variants?.some(v => v.id === selection.id));
      if (!single) return !0;
      const variant = single.variants?.find(v => v.id === selection.id);
      return variant ? variant.available === !0 : !1
    }
    getSubmitButtonText() {
      if (!this.isBundleMode) return this.querySelector('product-form form button[type="submit"]')?.dataset.addToCartText || "Add to cart";
      if (this.isBundleReady()) return this.querySelector('product-form form button[type="submit"]')?.dataset.addToCartText || "Add to Cart";
      const selections = this.getBundleSelections();
      if (this.hasBundleFamilyMismatch()) return "Update Your Selection";
      const oosCount = selections.filter(selection => {
        const id = Number(selection?.id);
        return !Number.isFinite(id) || id <= 0 ? !1 : !this.isSelectionAvailable(selection)
      }).length;
      return oosCount > 0 ? `${oosCount} ${oosCount===1?"Item Is":"Items Are"} Out of Stock` : "Choose Shirt Sizes"
    }
    updateBundleModeUi() {
      if (!this.isCustomPackEligible()) return;
      const currentValue = this.querySelector(".liquid-pdp__pack-selector-current-value");
      currentValue && (currentValue.textContent = this.selectedPackSize || "Single");
      const singlesRadio = this.querySelector('input[data-size="Single"]'),
        bundleRadio = this.querySelector('input[data-bundle-mode="true"]');
      bundleRadio && this.isBundleMode ? bundleRadio.checked = !0 : singlesRadio && this.dataset.productPackSize === "Single" && (singlesRadio.checked = !0);
      const productFound = this.getProductById(Number(this.dataset.productId));
      productFound && this.updateFormState(productFound);
      const submitButton = this.querySelector('product-form form button[type="submit"]');
      if (submitButton && this.isBundleMode) {
        const ready = this.isBundleReady();
        submitButton.disabled = !ready || this.isBundleRenderInFlight();
        const submitButtonText = submitButton.querySelector(".js-button-text");
        submitButtonText && (submitButtonText.innerHTML = this.getSubmitButtonText()), this.dataset.productAvailable = "true"
      }
      const productForm = this.querySelector("product-form");
      productForm?.renderBundleBuilderState && productForm.renderBundleBuilderState()
    }
    setBundleMode(isBundleMode) {
      if (!this.isCustomPackEligible()) return;
      const next = isBundleMode ? "true" : "false";
      this.dataset.bundleMode = next;
      const wrapper = this.querySelector(".t-custom-pack-wrapper");
      wrapper && wrapper.classList.toggle("t-custom-pack-wrapper--shown", isBundleMode), this.updateBundleModeUi()
    }
    async enterBundleMode() {
      if (!this.isCustomPackEligible()) return;
      const handle = this.dataset.bundleProductHandle;
      if (!handle) {
        console.error("%c enterBundleMode: missing data-bundle-product-handle", "color: limegreen; font-weight: bold;");
        return
      }
      this.setBundleMode(!0), this.uncheckPackTiles(), this.setColorDisplayCustom();
      const preRendered = this.getPreRenderedBundleProduct(handle);
      if (preRendered) {
        this.applyBundleProductPresentation(preRendered);
        return
      }
      try {
        const response = await fetch(`${window.Shopify.routes.root}products/${handle}.js`);
        if (!response.ok) throw new Error(`fetch failed: ${response.status}`);
        const productData = await response.json();
        if (!this.isBundleMode || this.dataset.bundleProductHandle !== handle) return;
        this.applyBundleProductPresentation(productData)
      } catch (error) {
        console.error("%c enterBundleMode: fetch threw", "color: limegreen; font-weight: bold;", error)
      }
    }
    getPreRenderedBundleProduct(handle) {
      const list = this.jsonData?.bundle_products_data_json;
      if (!Array.isArray(list) || list.length === 0) return null;
      const match = list.find(p => p?.handle === handle);
      return match || null
    }
    exitBundleMode() {
      if (!this.isCustomPackEligible()) return;
      this.bundleSelections = [];
      const tcp = this.querySelector("t-custom-pack");
      tcp && (tcp.slotStyles = [], typeof tcp.renderSlots == "function" && tcp.renderSlots());
      const gallery = this.productGallery;
      gallery && (gallery.style.opacity = ""), this.setBundleMode(!1)
    }
    ensureBundleUiHidden() {
      const shownWrappers = this.querySelectorAll(".t-custom-pack-wrapper--shown");
      if (!(shownWrappers.length > 0 || this.dataset.bundleMode === "true")) return;
      this.dataset.bundleMode = "false", shownWrappers.forEach(wrapper => wrapper.classList.remove("t-custom-pack-wrapper--shown"));
      const productForm = this.querySelector("product-form");
      productForm?.renderBundleBuilderState && productForm.renderBundleBuilderState()
    }
    uncheckPackTiles() {
      this.isCustomPackEligible() && this.querySelectorAll('product-colors input[type="radio"]').forEach(input => {
        input.closest("t-custom-pack") || (input.checked = !1)
      })
    }
    setColorDisplayCustom() {
      if (!this.isCustomPackEligible()) return;
      const display = this.querySelector("#color-display");
      if (!display) return;
      const toggle = this.querySelector("#toggle-colors");
      toggle && toggle.remove(), display.textContent = "Custom Colors"
    }
    formatSizeLabel(value) {
      const t = getPdpTranslations();
      switch (value) {
        case "XS":
        case "XSM":
          return t.size_x_small || "X-Small";
        case "S":
        case "SM":
          return t.size_small || "Small";
        case "M":
        case "MD":
          return t.size_medium || "Medium";
        case "L":
        case "LG":
          return t.size_large || "Large";
        case "XL":
        case "XLG":
          return t.size_x_large || "X-Large";
        case "2XL":
        case "2XLG":
          return t.size_2x_large || "2X-Large";
        case "3XL":
        case "3XLG":
          return t.size_3x_large || "3X-Large";
        case "4XL":
        case "4XLG":
          return t.size_4x_large || "4X-Large";
        default:
          return value
      }
    }
    getMainVariantSelects() {
      return Array.from(this.querySelectorAll("variant-selects")).find(el => !el.closest("t-custom-pack") && el.style.display !== "none") || null
    }
    syncMainSizeFromBundle() {
      if (!this.isCustomPackEligible()) return;
      const selections = Array.isArray(this.bundleSelections) ? this.bundleSelections : [];
      if (!selections.length) return;
      const sizes = new Set(selections.map(s => s?.title).filter(Boolean));
      if (sizes.size === 0) return;
      const main = this.getMainVariantSelects();
      if (!main) return;
      const sizeDisplay = main.querySelector(".liquid-pdp__variant-selector-buttons")?.previousElementSibling?.querySelector(".js-selected-size-display"),
        allSized = selections.filter(s => s?.title).length === selections.length;
      if (sizes.size > 1 || !allSized) {
        main.querySelectorAll('input[type="radio"]:checked').forEach(i => {
          i.checked = !1
        }), sizeDisplay && (sizeDisplay.textContent = "Mixed Sizes"), this.dataset.selectedSize = "";
        return
      }
      const [size] = sizes, radios = main.querySelectorAll('input[type="radio"]');
      let matched = !1;
      radios.forEach(input => {
        const isMatch = input.value === size;
        input.checked = isMatch, isMatch && (matched = !0)
      }), matched && sizeDisplay && (sizeDisplay.textContent = this.formatSizeLabel(size)), this.dataset.selectedSize = matched ? size : ""
    }
    getBundleSelectionGalleryMedia() {
      const selections = Array.isArray(this.bundleSelections) ? this.bundleSelections : [],
        singles = this.jsonData?.singles_data_json;
      if (!selections.length || !Array.isArray(singles) || !singles.length) return [];
      const resolvedSingles = [];
      if (selections.forEach(selection => {
          const byHandle = selection?.handle ? singles.find(p => p.handle === selection.handle) : null,
            byVariant = byHandle ? null : singles.find(p => p.variants?.some(v => v.id === selection?.id)),
            single = byHandle || byVariant;
          single && resolvedSingles.push(single)
        }), !resolvedSingles.length) return [];
      const uniqueSingles = [],
        seenHandles = new Set;
      if (resolvedSingles.forEach(single => {
          const handle = single.handle || "";
          !handle || seenHandles.has(handle) || (seenHandles.add(handle), uniqueSingles.push(single))
        }), !uniqueSingles.length) return [];

      function mapImageMedia(mediaItem) {
        const src = mediaItem?.src || mediaItem?.preview_image?.src || "";
        return src ? {
          media_type: "image",
          src,
          alt: mediaItem?.alt || ""
        } : null
      }

      function getFeaturedImage(single) {
        const featured = single?.featured_image,
          src = featured?.src || featured?.url || (typeof featured == "string" ? featured : "") || single?.images?.[0]?.src || single?.media?.[0]?.src || "";
        return src ? {
          media_type: "image",
          src,
          alt: single?.title || ""
        } : null
      }
      if (uniqueSingles.length === 1) {
        const single = uniqueSingles[0],
          imageMedia = Array.isArray(single?.media) ? single.media.filter(item => item?.media_type === "image").map(mapImageMedia).filter(Boolean) : [];
        if (imageMedia.length) return imageMedia;
        const featured = getFeaturedImage(single);
        return featured ? [featured] : []
      }
      return uniqueSingles.map(single => getFeaturedImage(single)).filter(Boolean)
    }
    getBundleProductFeaturedImageMedia() {
      const handle = this.dataset.bundleProductHandle,
        cached = this.bundleProductFeaturedImage,
        cachedSrc = cached?.handle === handle ? cached.src : "",
        src = this.getPreRenderedBundleProduct(handle)?.featured_image || cachedSrc;
      return src ? {
        media_type: "image",
        src: src.includes("?") ? src : `${src}?`,
        alt: this.dataset.productTitle || "Build your own pack"
      } : null
    }
    updateBundleGalleryFromSelections() {
      if (!this.isCustomPackEligible() || !this.isBundleMode) return;
      const gallery = this.productGallery;
      if (!gallery || typeof gallery.updateGalleryMedia != "function") return;
      const selectionMedia = this.getBundleSelectionGalleryMedia(),
        media = selectionMedia.length ? selectionMedia : [this.getBundleProductFeaturedImageMedia() || {
          media_type: "image",
          src: "https://cdn.shopify.com/s/files/1/0220/4008/4552/files/custom-pack-shirts-in-bag.jpg?v=1",
          alt: "Build your own pack"
        }];
      gallery.style.opacity = "", gallery.updateGalleryMedia(media, null, null, null)
    }
    updateBundleTileImage(featuredImageUrl) {
      if (!featuredImageUrl) return;
      const tile = this.querySelector("product-colors [data-tcp-byo]"),
        tileImage = tile?.querySelector("img");
      if (!tileImage) return;
      tile.setAttribute("data-has-product-image", "");
      const separator = featuredImageUrl.includes("?") ? "&" : "?",
        nextSrc = `${featuredImageUrl}${separator}width=300`;
      tileImage.getAttribute("src") !== nextSrc && (tileImage.src = nextSrc)
    }
    applyBundleProductPresentation(productData) {
      if (this.isCustomPackEligible() && productData) {
        if (this.dataset.productId = productData.id, this.dataset.productHandle = productData.handle, this.dataset.productTitle = productData.title, this.bundleProductFeaturedImage = {
            handle: productData.handle,
            src: productData.featured_image || ""
          }, this.updateBundleTileImage(productData.featured_image), this.updateBundleGalleryFromSelections(), productData.price_ui) {
          this.updateProductPriceFromProductData(productData);
          return
        }
        if (this.productPriceBlock && Number.isFinite(Number(productData.price))) {
          const priceFmt = this.formatPackProgressMoney(productData.price),
            hasCompare = Number(productData.compare_at_price) > Number(productData.price),
            compareFmt = hasCompare ? this.formatPackProgressMoney(productData.compare_at_price) : "",
            priceUi = {
              has_compare_at_row: hasCompare,
              compare_at_price_formatted: compareFmt,
              product_price: productData.price / 100,
              product_price_formatted: priceFmt,
              discounted_price: productData.price / 100,
              discounted_price_formatted: priceFmt,
              is_weekly_deal: !1,
              has_promo_discount: !1,
              promo_discount_percentage: 0,
              is_clearance: !1,
              is_final_sale: !1,
              active_promo_holiday_name: "",
              weekly_deal_ends_in_html: "",
              promo_ends_in_html: ""
            };
          this.productPriceBlock.classList.remove("pdp-product-price-wrapper--manual-discount-active"), this.productPriceBlock.classList.remove("pdp-product-price-wrapper--deal-row-active"), this.productPriceBlock.innerHTML = this.buildProductPriceHtml(priceUi), this.updatePackPerItemPrice(productData.price), this.dataset.productPrice = (productData.price / 100).toString(), this.dataset.productPriceFormatted = priceFmt
        }
      }
    }
  }
  customElements.define("product-info", ProductInfo)
}
if (!customElements.get("discount-bar")) {
  class DiscountBar extends HTMLElement {
    constructor() {
      super()
    }
    connectedCallback() {
      if (this.dataset.isClearance !== "true" && (this.productInfo = this.closest("product-info"), this.promoBar = this.querySelector(".liquid-pdp__discount-bar--promo-bar"), this.promoButton = this.querySelector(".liquid-pdp__discount-bar--promo-button"), this.text = this.querySelector(".js-discount-text"), this.appliedText = this.querySelector(".js-discount-bar--applied-text"), this.symbol = this.dataset.currencySymbol, this.isWeeklyDeal = this.dataset.isWeeklyDeal === "true", this.useMetaobjectPromo = this.dataset.useMetaobjectPromo === "true", this.isWeeklyDeal || this.useMetaobjectPromo)) {
        const promoBar = this.promoBar,
          discountButton = this.promoButton,
          appliedText = this.appliedText,
          code = this.dataset.discountCodeName;
        promoBar.addEventListener("click", applyDiscountCode2);
        async function applyDiscountCode2() {
          const resetAppliedText = () => setTimeout(() => appliedText.textContent = "", 1500);
          navigator.clipboard.writeText(code), discountButton.classList.add("checked"), promoBar.style.pointerEvents = "none", promoBar.style.cursor = "default", appliedText.textContent = getPdpTranslations().applied || "Applied!";
          try {
            (await fetch(`${window.Shopify.routes.root}discount/${code}`, {
              method: "GET",
              headers: {
                "Content-Type": "application/json"
              }
            })).ok && document.dispatchEvent(new CustomEvent("cartaddsuccess", {
              detail: {
                openCart: !1,
                refreshCart: !0
              }
            })), resetAppliedText()
          } catch (error) {
            console.error("ERR:", error), resetAppliedText()
          }
        }
      }
    }
    hideAppliedTextOnSmallScreens() {
      const discountBar = this.querySelector(".liquid-pdp__discount-bar");
      !discountBar || !this.appliedText || (discountBar.offsetWidth > window.innerWidth * .6 ? this.appliedText.classList.add("hidden") : this.appliedText.classList.remove("hidden"))
    }
  }
  customElements.define("discount-bar", DiscountBar)
}
const KLAVIYO_KMAIL_SUBSCRIBE_URL = "https://manage.kmail-lists.com/ajax/subscriptions/subscribe",
  KLAVIYO_FOOTER_MARKETING_LIST_ID = "LUzTHf";
async function subscribeKlaviyoFooterMarketingList(email) {
  const body = new URLSearchParams({
      g: KLAVIYO_FOOTER_MARKETING_LIST_ID,
      email,
      $source: "pdp-back-in-stock-notify-me"
    }),
    listResponse = await fetch(KLAVIYO_KMAIL_SUBSCRIBE_URL, {
      method: "POST",
      headers: {
        "Content-Type": "application/x-www-form-urlencoded"
      },
      body: body.toString()
    }),
    responseText = await listResponse.text();
  if (!listResponse.ok) {
    const detail = responseText.slice(0, 500),
      err = new Error(`HTTP ${listResponse.status} ${listResponse.statusText}${detail?` \u2014 ${detail}`:""}`);
    throw err.status = listResponse.status, err.responseBody = detail, err
  }
  return listResponse
}
if (!customElements.get("klaviyo-notify-me")) {
  class KlaviyoNotifyMe extends HTMLElement {
    constructor() {
      super()
    }
    connectedCallback() {
      this.init()
    }
    init() {
      this.form = this.querySelector("form"), this.button = this.querySelector("button"), this.emailInput = this.querySelector("input"), this.successMessage = this.querySelector(".js-success-message"), this.form.addEventListener("submit", async event => {
        event.preventDefault(), this.button.classList.add("loading"), this.button.setAttribute("aria-busy", "true"), this.emailInput.setAttribute("disabled", !0), this.querySelector(".loading__spinner").classList.remove("hidden");
        const email = this.emailInput.value.trim();
        if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) {
          this.emailInput.setCustomValidity(getPdpTranslations().valid_email_error || "Please enter a valid email address"), this.emailInput.reportValidity();
          return
        }
        this.emailInput.setCustomValidity("");
        const variantId = this.form.querySelector('input[name="variant_id"]').value,
          options = {
            method: "POST",
            headers: {
              accept: "application/json",
              revision: "2024-06-15",
              "content-type": "application/json"
            },
            body: JSON.stringify({
              data: {
                type: "back-in-stock-subscription",
                attributes: {
                  profile: {
                    data: {
                      type: "profile",
                      attributes: {
                        email: `${email}`
                      }
                    }
                  },
                  channels: ["EMAIL"]
                },
                relationships: {
                  variant: {
                    data: {
                      type: "catalog-variant",
                      id: `$shopify:::$default:::${variantId}`
                    }
                  }
                }
              }
            })
          };
        if ((await fetch("https://a.klaviyo.com/client/back-in-stock-subscriptions/?company_id=Lj2344", options)).ok) {
          this.successMessage.classList.remove("visually-hidden"), this.form.classList.add("visually-hidden");
          try {
            await subscribeKlaviyoFooterMarketingList(email)
          } catch (err) {
            console.error("[KlaviyoNotifyMe] footer list subscribe failed (BIS succeeded; marketing list not updated)", err.message, err.responseBody != null ? err.responseBody : "")
          }
        }
        this.button.classList.remove("loading"), this.button.removeAttribute("aria-busy"), this.emailInput.removeAttribute("disabled"), this.querySelector(".loading__spinner").classList.add("hidden")
      }), this.emailInput.addEventListener("input", () => {
        const email = this.emailInput.value.trim();
        /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email) ? (this.button.removeAttribute("disabled"), this.emailInput.setCustomValidity("")) : (this.button.setAttribute("disabled", !0), this.emailInput.setCustomValidity(getPdpTranslations().valid_email_error || "Please enter a valid email address"))
      })
    }
  }
  customElements.define("klaviyo-notify-me", KlaviyoNotifyMe)
}
if (!customElements.get("sticky-add-to-cart")) {
  class StickyAddToCart extends HTMLElement {
    oldText = "";
    constructor() {
      super(), this.observer = null, this.mutationObserver = null, this.productForm = null
    }
    connectedCallback() {
      this.init(), this.setupMutationObserver()
    }
    setupMutationObserver() {
      this.mutationObserver = new MutationObserver(mutations => {
        document.querySelector("product-form") !== this.productForm && (this.cleanupObserver(), this.init())
      }), this.mutationObserver.observe(document.body, {
        childList: !0,
        subtree: !0
      })
    }
    cleanupObserver() {
      this.observer && (this.observer.disconnect(), this.observer = null)
    }
    init() {
      this.productForm = document.querySelector("product-form"), this.productForm && (this.button = this.querySelector("button"), this.button.addEventListener("click", () => {
        const targetElement = document.querySelector(".liquid-pdp__header"),
          selectedVariant = document.querySelector("variant-selects input:checked");
        if (targetElement) {
          const offsetTop = targetElement.getBoundingClientRect().top + window.scrollY - 87;
          targetElement.scrollIntoView({
            top: offsetTop,
            behavior: "smooth"
          }), selectedVariant && (this.oldText = this.button.textContent, this.button.textContent = getPdpTranslations().adding_to_cart || "Adding to Cart...", document.querySelector('product-form button[type="submit"]').click(), setTimeout(() => {
            this.button.textContent = this.oldText
          }, 1500))
        }
      }), this.observer = new IntersectionObserver(entries => {
        entries.forEach(entry => {
          const rect = entry.boundingClientRect;
          !entry.isIntersecting && rect.bottom <= 0 ? this.classList.remove("hidden") : this.classList.add("hidden")
        })
      }, {
        root: null,
        rootMargin: "0px",
        threshold: 0
      }), this.observer.observe(this.productForm))
    }
    disconnectedCallback() {
      this.cleanupObserver(), this.mutationObserver && (this.mutationObserver.disconnect(), this.mutationObserver = null)
    }
  }
  customElements.define("sticky-add-to-cart", StickyAddToCart)
}
if (!customElements.get("open-size-chart")) {
  class OpenSizeChart extends HTMLElement {
    optionName = null;
    constructor() {
      super()
    }
    connectedCallback() {
      this.optionName = this.dataset.optionName || null, this.init()
    }
    init() {
      this.addEventListener("click", this.openModal.bind(this)), this.addEventListener("keydown", e => {
        e.key !== "Enter" && e.key !== " " && e.key !== "Spacebar" || (e.preventDefault(), this.openModal())
      })
    }
    openModal() {
      const sizeChartModal = document.querySelector("size-chart-modal, size-chart-modal-tiles");
      sizeChartModal && (sizeChartModal.optionName = this.optionName, sizeChartModal.open())
    }
  }
  customElements.define("open-size-chart", OpenSizeChart)
}
if (!customElements.get("open-compare-modal")) {
  class OpenCompareModal extends HTMLElement {
    constructor() {
      super()
    }
    connectedCallback() {
      this.init()
    }
    init() {
      this.addEventListener("click", () => {
        const compareModal = document.querySelector("compare-modal"),
          style = this.dataset.style;
        compareModal && compareModal.open(style)
      })
    }
  }
  customElements.define("open-compare-modal", OpenCompareModal)
}
if (!customElements.get("compare-modal")) {
  class CompareModal extends HTMLElement {
    constructor() {
      super()
    }
    connectedCallback() {
      this.querySelectorAll(".js-compare-modal-radio").forEach(radio => {
        radio.addEventListener("change", e => {
          this.querySelectorAll(".js-block-container").forEach(container => {
            container.dataset.category === e.target.value ? container.classList.add("is-active") : container.classList.remove("is-active")
          })
        })
      })
    }
  }
  customElements.define("compare-modal", CompareModal)
}
if (!customElements.get("pdp-style-it-with")) {
  class PdpStyleItWith extends HTMLElement {
    #clickHandler = this.handleClick.bind(this);
    connectedCallback() {
      this.addEventListener("click", this.#clickHandler), this.initSwiper(), this.clearanceCards = Array.from(this.querySelectorAll("[data-clearance-card]")), this.clearanceCards.length && (typeof ClearanceTierPricing > "u" || (this.unsubscribeClearancePricing = ClearanceTierPricing.subscribe(count => this.applyClearanceTierPricing(count))))
    }
    disconnectedCallback() {
      this.removeEventListener("click", this.#clickHandler), this.swiper?.destroy(!0, !0), this.swiper = null, this.unsubscribeClearancePricing?.()
    }
    handleClick(event) {
      if (event.target.closest("[data-sitw-prev], [data-sitw-next]") || event.target.closest("quick-add-button")) return;
      event.target.closest(".pdp-style-it-with__item")?.querySelector("quick-add-button")?.click()
    }
    initSwiper() {
      const swiperElement = this.querySelector(".pdp-style-it-with__swiper");
      this.prevArrow = this.querySelector("[data-sitw-prev]"), this.nextArrow = this.querySelector("[data-sitw-next]"), !(!swiperElement || typeof Swiper > "u") && (this.swiper = new Swiper(swiperElement, {
        slidesPerView: 3.5,
        slidesPerGroup: 3,
        spaceBetween: 10,
        loop: !1,
        watchOverflow: !0,
        a11y: {
          slideRole: "listitem"
        },
        mousewheel: {
          enabled: !0,
          forceToAxis: !0,
          releaseOnEdges: !0
        },
        navigation: this.nextArrow && this.prevArrow ? {
          nextEl: this.nextArrow,
          prevEl: this.prevArrow
        } : null
      }), window.enablePdpDesktopSwiperMousewheel?.(this.swiper))
    }
    applyClearanceTierPricing(count) {
      const percentage = ClearanceTierPricing.getDiscountPercentage(Number(count || 0) + 1);
      this.clearanceCards.forEach(card => {
        const tierPrice = card.getAttribute(`data-clearance-price-${percentage}`);
        if (!tierPrice) return;
        const price = card.querySelector("[data-clearance-price]");
        price && (price.textContent = tierPrice);
        const discount = card.querySelector("[data-clearance-discount]"),
          template = card.dataset.percentOffTemplate;
        discount && template && (discount.textContent = template.replace("%PCT%", percentage))
      })
    }
  }
  customElements.define("pdp-style-it-with", PdpStyleItWith)
}

function fetchConfig(type = "json") {
  return {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      Accept: `application/${type}`
    }
  }
}

function handleNotReturningSwatches(productInfo = document.querySelector("product-info")) {
  if (!productInfo) return;
  const productColors = productInfo.querySelector("product-colors");
  if (!productColors) return;
  const product_color = productColors.querySelector("input:checked");
  if (product_color && product_color.dataset.notReturning === "true" && product_color.dataset.disabled === "true") {
    const first_color = productInfo.dataset.showOnlyClearance === "true" ? productColors.querySelector('.js-clearance-swatches input[data-is-clearance="true"]:not(.disabled):not([data-disabled="true"]):not(:checked)') : productColors.querySelector("input");
    first_color && first_color.click()
  }
}

function dataLayerPageView() {
  const productInfo = document.querySelector("product-info");
  if (!productInfo) return;
  const packSize = productInfo.dataset.productPackSize;
  let cartSource;
  productInfo.dataset.pdpType === "popup" ? cartSource = "Quick View" : cartSource = packSize === "Single" ? "PDP Singles" : "PDP Curated Pack", window.dataLayer = window.dataLayer || [], dataLayer.push({
    ecommerce: null
  }), window.dataLayer.push({
    event: "view_item",
    cart_source: cartSource,
    membership_status: productInfo.dataset.membershipStatus,
    ...window.intelligemsMeta,
    userId: productInfo.dataset.customerId || null,
    page_type: "Product Detail Page",
    color_pack: productInfo.dataset.colorPack,
    login_status: productInfo.dataset.loginStatus,
    pdp_type: productInfo.dataset.pdpType,
    pack_quantity: productInfo.dataset.packQuantity,
    ecommerce: {
      currency: productInfo.dataset.ecommerceCurrency,
      value: Number(productInfo.dataset.productPrice),
      items: [{
        item_id: Number(productInfo.dataset.productId),
        cart_source: cartSource,
        item_name: productInfo.dataset.productTitle,
        coupon: "",
        discount: Number(productInfo.dataset.productDiscount),
        index: 1,
        item_brand: productInfo.dataset.productBrand,
        item_category: productInfo.dataset.productCategory,
        item_category2: productInfo.dataset.productCategory2,
        item_category3: Number(productInfo.dataset.productCategory3),
        item_category4: productInfo.dataset.selectedSize,
        item_category5: productInfo.dataset.productCategory5,
        item_list_id: "",
        item_list_name: "",
        item_variant: productInfo.dataset.colorPack,
        price: Number(productInfo.dataset.productPrice),
        quantity: 1,
        style_number: productInfo.dataset.styleNumber ? productInfo.dataset.styleNumber : "",
        sku_id: productInfo.dataset.sku ? productInfo.dataset.sku : "",
        variant_id: productInfo.dataset.variantId ? productInfo.dataset.variantId : ""
      }]
    }
  })
}
window.addEventListener("DOMContentLoaded", () => {
  handleNotReturningSwatches(), document.addEventListener("cartaddsuccess", handleCartUpdate), document.addEventListener("cartremovesuccess", handleCartUpdate), document.addEventListener("cartupdatesuccess", handleCartUpdate), document.addEventListener("cartmembershipaddsuccess", handleCartUpdate);
  async function handleCartUpdate() {
    const productInfo = document.querySelector("quick-modal.active product-info") || document.querySelector("product-info");
    if (!productInfo) return;
    const dataUrl = productInfo.dataset.url;
    if (dataUrl) {
      productInfo.responseCache?.clear();
      try {
        const htmlSection = await (await fetch(`${dataUrl}?view=pdp-liquid-quick-add`)).text(),
          html = new DOMParser().parseFromString(htmlSection, "text/html");
        updateInsiderClubUpsell(html, productInfo), productInfo.updateExpectedShipping?.(html), updateCashbackMessage(html), updateStoreCreditInfo(html), updatePdpModal(html), refreshClearanceProgressBarCount(productInfo), checkRivoCashbackProfile()
      } catch (e) {
        console.error(e)
      }
    }
  }
});
async function applyDiscountCode(args = {}) {
  const {
    code,
    openCart = !1,
    refreshCart = !0
  } = args;
  if (code) try {
    (await fetch(`${window.Shopify.routes.root}discount/${code}`, {
      method: "GET",
      headers: {
        "Content-Type": "application/json"
      }
    })).ok && document.dispatchEvent(new CustomEvent("cartaddsuccess", {
      detail: {
        openCart,
        refreshCart
      }
    }))
  } catch (error) {
    console.error("ERR:", error)
  }
}

function updateInsiderClubUpsell(html, root = document) {
  const insiderUpsell = html.querySelector(".js-insider-club-upsell"),
    productInfo = root.matches?.("product-info") ? root : root.querySelector("product-info");
  if (!productInfo) return;
  const current = Array.from(productInfo.querySelectorAll(".js-insider-club-upsell")).find(node => node.style.display !== "none");
  if (!insiderUpsell) {
    productInfo.querySelectorAll(".js-insider-club-upsell").forEach(node => node.remove());
    return
  }
  const reveal = revealAnimatedNode;
  if (current) {
    const currentCheckbox = current.querySelector('input[name="insider-club-upsell"]'),
      nextCheckbox = insiderUpsell.querySelector('input[name="insider-club-upsell"]');
    productInfo?.hasAttribute("data-purchase-test-active") && productInfo.querySelector("pdp-purchase-test")?.isEnabled?.() && currentCheckbox && nextCheckbox && (nextCheckbox.checked = currentCheckbox.checked, nextCheckbox.toggleAttribute("checked", currentCheckbox.checked)), HTMLUpdateUtility.viewTransition(current, insiderUpsell, [], [reveal])
  } else {
    const slot = productInfo.querySelector("[data-insider-upsell-slot]"),
      quickAddSlot = productInfo.querySelector(".js-quick-modal-insider-wrapper");
    if (!slot && !quickAddSlot) return;
    const next = insiderUpsell.cloneNode(!0);
    quickAddSlot ? quickAddSlot.appendChild(next) : slot.after(next), reveal(next)
  }
  productInfo.syncManualDiscountPriceUi?.(), requestAnimationFrame(() => productInfo.syncManualDiscountPriceUi?.()), window.setTimeout(() => productInfo.syncManualDiscountPriceUi?.(), 250)
}

function updateCashbackMessage(html) {
  const cashbackMessage = html.querySelector("cashback-message"),
    current = document.querySelector("cashback-message");
  cashbackMessage && current && HTMLUpdateUtility.viewTransition(current, cashbackMessage, [])
}

function updateStoreCreditInfo(html, root = document) {
  const storeCreditInfo = html.querySelector(".pdp-store-credit-info"),
    current = root.querySelector(".pdp-store-credit-info");
  storeCreditInfo && current && HTMLUpdateUtility.viewTransition(current, storeCreditInfo, [], [newNode => {
    newNode.classList.contains("anim-slide-up") && (newNode.setAttribute("data-animate-init", ""), newNode.classList.add("is-visible"))
  }])
}

function updatePdpModal(html) {
  const pdpModal = html.querySelector('pdp-modal:not([is-static="true"])'),
    current = document.querySelector('pdp-modal:not([is-static="true"])');
  pdpModal && current && HTMLUpdateUtility.viewTransition(current, pdpModal, [], [newNode => {
    newNode.classList.contains("anim-slide-up") && (newNode.setAttribute("data-animate-init", ""), newNode.classList.add("is-visible"))
  }])
}

function updateGalleryPromoText(html) {
  const promoText = html.querySelector(".gallery-promo-text-overlay"),
    current = document.querySelector(".gallery-promo-text-overlay");
  promoText && current && HTMLUpdateUtility.viewTransition(current, promoText, [])
}

function updateVdayBadge(html) {
  const productInfo = document.querySelector("product-info");
  if (!(productInfo?.dataset.isVdayLp === "true" || window.location.pathname.includes("/pages/lp/valentine")) || document.querySelector(".vday-badge")) return;
  const galleryMain = document.querySelector(".liquid-pdp__gallery-main");
  if (!galleryMain) return;
  const badgeText = (productInfo?.dataset.department || "").toLowerCase() === "womens" ? "\u{1F49D} Great Gift for Her" : "\u{1F381} Great Gift for Him",
    badge = document.createElement("div");
  badge.className = "vday-badge", badge.innerHTML = `<span class="vday-badge__label">${badgeText}</span>`, galleryMain.appendChild(badge)
}
window.updateVdayBadge = updateVdayBadge;

function getRatingBreakdown(scope = document) {
  const block = scope.querySelector(".oke-w-breakdownModule-distribution");
  if (!block) return null;
  const ratings = [...block.querySelectorAll(".oke-w-breakdownModule-distribution-label-number")],
    counts = [...block.querySelectorAll(".oke-w-breakdownModule-distribution-count")],
    toNumber = txt => {
      const clean = txt.trim().toLowerCase().replace(/,/g, "");
      return clean.endsWith("k") ? Math.round(parseFloat(clean) * 1e3) : clean.endsWith("m") ? Math.round(parseFloat(clean) * 1e6) : parseInt(clean, 10)
    },
    data = ratings.map((rEl, i) => ({
      rating: parseInt(rEl.textContent.trim(), 10),
      reviews: toNumber(counts[i]?.textContent || "0")
    }));
  return data.length === 0 ? null : data.sort((a, b) => a.rating - b.rating)
}
document.addEventListener("DOMContentLoaded", () => updateOkendoReviewsRecommendations());

function updateOkendoReviewsRecommendations() {
  let count = 0;
  const ratingTimeout = setInterval(() => {
    if (count++, count > 10) {
      clearInterval(ratingTimeout);
      return
    }
    const ratingBreakdown = getRatingBreakdown();
    if (ratingBreakdown) {
      clearInterval(ratingTimeout);
      const ratingPercentage = percentAbove(ratingBreakdown),
        recWrappers = document.querySelectorAll(".liquid-pdp__reviews-recommendations");
      recWrappers.length > 0 && recWrappers.forEach(recWrapper => {
        const recPercentage = recWrapper.querySelector(".liquid-pdp__reviews-recommendations-percentage");
        recPercentage && ratingPercentage > 55 && (recPercentage.innerHTML = `<span>${ratingPercentage}%</span>`, revealRecommendations(recWrapper))
      })
    }
  }, 1e3)
}

function revealRecommendations(el) {
  const parent = el.closest(".liquid-pdp__header");
  if (!window.setupScrollAnimations) {
    el.style.animation = "none", el.style.opacity = "0", el.classList.remove("hidden"), requestAnimationFrame(() => {
      el.style.transition = "opacity 0.4s ease", el.style.opacity = "1"
    });
    return
  }
  if (!parent || parent.classList.contains("is-visible")) {
    el.classList.remove("hidden");
    return
  }
  parent.addEventListener("transitionend", function onEnd(e) {
    e.propertyName === "opacity" && (parent.removeEventListener("transitionend", onEnd), setTimeout(() => el.classList.remove("hidden"), 100))
  })
}

function revealAnimatedNode(node) {
  node.classList.contains("anim-slide-up") && (node.setAttribute("data-animate-init", ""), node.classList.add("is-visible"))
}
const SHIPS_FREE_HIDDEN_CLASS = "expected-shipping__ships-free--hidden",
  SHIPS_FREE_FADE_MS = 300;

function getShipsFreeBadge(expectedShipping) {
  return expectedShipping?.querySelector(".js-ships-free")
}

function getShipsFreeBadgeState(badge) {
  return !badge || badge.classList.contains(SHIPS_FREE_HIDDEN_CLASS) ? "" : badge.dataset.shipsFreeState || ""
}

function carryOverShipsFreeBadge(currentRow, nextRow) {
  const current = getShipsFreeBadge(currentRow),
    next = getShipsFreeBadge(nextRow);
  !current || !next || next.replaceWith(current.cloneNode(!0))
}

function getLiveShipsFreeBadge(productInfo) {
  return getShipsFreeBadge(productInfo.expectedShipping)
}

function hideShipsFreeBadge(productInfo) {
  requestAnimationFrame(() => getLiveShipsFreeBadge(productInfo)?.classList.add(SHIPS_FREE_HIDDEN_CLASS))
}

function showShipsFreeBadge(productInfo, nextBadge) {
  const badge = getLiveShipsFreeBadge(productInfo);
  badge && (badge.classList.add(SHIPS_FREE_HIDDEN_CLASS), badge.replaceChildren(...nextBadge.cloneNode(!0).childNodes), badge.dataset.shipsFreeState = nextBadge.dataset.shipsFreeState || "", requestAnimationFrame(() => getLiveShipsFreeBadge(productInfo)?.classList.remove(SHIPS_FREE_HIDDEN_CLASS)))
}

function animateShipsFreeBadge(productInfo, nextBadge) {
  const badge = getLiveShipsFreeBadge(productInfo);
  if (!badge || !nextBadge) return;
  const currentState = getShipsFreeBadgeState(badge),
    nextState = getShipsFreeBadgeState(nextBadge);
  if (currentState !== nextState) {
    if (!nextState) {
      hideShipsFreeBadge(productInfo);
      return
    }
    if (!currentState) {
      showShipsFreeBadge(productInfo, nextBadge);
      return
    }
    hideShipsFreeBadge(productInfo), setTimeout(() => showShipsFreeBadge(productInfo, nextBadge), SHIPS_FREE_FADE_MS)
  }
}

function percentAbove(dist, threshold = 3) {
  const total = dist.reduce((sum, {
    reviews
  }) => sum + reviews, 0);
  if (!total) return 0;
  const qualifying = dist.filter(({
    rating
  }) => rating >= threshold).reduce((sum, {
    reviews
  }) => sum + reviews, 0);
  return Math.round(qualifying / total * 100)
}

function logProductInfoDataAttributes() {
  document.querySelector("product-info")
}

function sendViewContent(currency, contents) {
  if (typeof edgetag != "function") return !1;
  const item = contents?.[0];
  return !item?.id || !item.title || !item.handle || !(item.item_price > 0) ? !1 : (edgetag("tag", "ViewContent", {
    currency,
    value: item.item_price,
    contents
  }), !0)
}

function initHomepageProductInfoViewContent() {
  if (window.location.pathname !== "/") return;
  const productInfo = document.querySelector("product-info");
  if (!productInfo || typeof edgetag != "function") return;
  let hasFired = !1;
  const observer = new IntersectionObserver(entries => {
    if (hasFired) return;
    const entry = entries[0];
    if (!entry?.isIntersecting || entry.intersectionRatio <= 0) return;
    const imageUrl = document.querySelector(".liquid-pdp__gallery-main")?.querySelector(".first-product-image img")?.src || null,
      contents = [{
        id: productInfo.dataset.productId,
        variantId: productInfo.dataset.variantId,
        sku: productInfo.dataset.sku,
        item_price: Number(productInfo.dataset.productPrice),
        title: productInfo.dataset.productTitle,
        handle: productInfo.dataset.productHandle,
        category: productInfo.dataset.productCategory,
        url: getProductUrl(productInfo.dataset.url),
        image: imageUrl,
        quantity: 1,
        type: "product"
      }];
    sendViewContent(productInfo.dataset.ecommerceCurrency, contents) && (hasFired = !0, observer.disconnect())
  }, {
    threshold: .1
  });
  observer.observe(productInfo)
}

function getProductUrl(datasetUrl) {
  return datasetUrl ? `${window.location.origin}${datasetUrl}` : window.location.href
}
window.addEventListener("load", initHomepageProductInfoViewContent), document.addEventListener("DOMContentLoaded", logProductInfoDataAttributes);
//# sourceMappingURL=/cdn/shop/t/645/assets/liquid-pdp.js.map?v=93288914042350078911791248801