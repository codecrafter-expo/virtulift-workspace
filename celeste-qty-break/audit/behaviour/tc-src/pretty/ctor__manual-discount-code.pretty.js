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