// source: https://www.trueclassictees.com/cdn/shop/t/645/assets/announcement-bar.js?v=103373317416650318881787853780
if (!customElements.get("announcement-bar")) {
  class AnnouncementBar extends HTMLElement {
    constructor() {
      super()
    }
    connectedCallback() {
      this.dataset.isSticky && (this.closest(".new-announcement-bar__wrapper").classList.add("is-sticky"), this.setNavHeight(), this.observeHeightChanges()), this.init(), this.setPromoCountdownRibbonColors(), this.startTimers(), this.handleRecartSubscription(), this.setupDiscountNotificationSlides(), this.setupApplyDiscountButtons();
      const popupLinks = this.querySelectorAll("span[data-popup-link]"),
        popupButtons = this.querySelectorAll("button.announcement-popup-trigger");
      popupLinks.forEach(link => {
        link.addEventListener("click", this.openImagePopup.bind(this))
      }), popupButtons.forEach(button => {
        button.addEventListener("click", this.openImagePopup.bind(this, button))
      }), this.modal = document.querySelector("image-modal")
    }
    observeHeightChanges() {
      this._lastHeight = this.offsetHeight, window.addEventListener("resize", () => {
        const currentHeight = this.offsetHeight;
        currentHeight !== this._lastHeight && (this._lastHeight = currentHeight, this.setNavHeight())
      })
    }
    setNavHeight() {
      const announcementBarHeight = this.offsetHeight - 1,
        mainNav = document.querySelector(".main-nav__wrapper");
      mainNav && (mainNav.style.top = `${announcementBarHeight}px`, document.documentElement.style.setProperty("--announcement-bar-height", `${announcementBarHeight}px`))
    }
    setPromoCountdownRibbonColors() {
      const styles = window.getComputedStyle(this);
      document.documentElement.style.setProperty("--promo-countdown-ribbon-bg", styles.backgroundColor), document.documentElement.style.setProperty("--promo-countdown-ribbon-color", styles.color)
    }
    init() {
      const swiperElement = this.querySelector(".js-swiper");
      if (!swiperElement) return;
      const duration = swiperElement.dataset.duration ? swiperElement.dataset.duration * 1e3 : 5e3,
        shouldLoop = swiperElement.querySelectorAll(".swiper-slide").length > 1,
        prefersReducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches,
        shouldAutoplay = shouldLoop && !prefersReducedMotion;
      this.swiper = new Swiper(swiperElement, {
        slidesPerView: 1,
        spaceBetween: 0,
        loop: shouldLoop,
        autoplay: shouldAutoplay ? {
          delay: duration
        } : !1,
        speed: 600,
        navigation: {
          prevEl: swiperElement.querySelector(".js-swiper-prev"),
          nextEl: swiperElement.querySelector(".js-swiper-next")
        }
      })
    }
    handleRecartSubscription() {
      typeof window.hasSubscribedWithRecart == "boolean" ? window.hasSubscribedWithRecart && this.removeRecartSlides() : document.addEventListener("recart:subscriptionChecked", () => {
        window.hasSubscribedWithRecart && this.removeRecartSlides()
      })
    }
    removeRecartSlides() {
      const recartSlides = this.querySelectorAll(".js-recart-slide");
      if (!recartSlides.length) return;
      this.swiper && (this.swiper.destroy(!0, !0), this.swiper = null), recartSlides.forEach(slide => slide.remove());
      const remainingSlides = this.querySelectorAll(".swiper-slide");
      if (remainingSlides.length === 0) {
        const swiperEl = this.querySelector(".js-swiper");
        swiperEl && swiperEl.remove()
      } else {
        if (remainingSlides.length <= 1) {
          const prev = this.querySelector(".js-swiper-prev"),
            next = this.querySelector(".js-swiper-next");
          prev && (prev.style.display = "none"), next && (next.style.display = "none")
        }
        this.init()
      }
      this.dataset.isSticky && this.setNavHeight()
    }
    setupDiscountNotificationSlides() {
      this.querySelectorAll("[data-show-discount-notification]").forEach(slide => {
        slide.addEventListener("click", () => null)
      })
    }
    setupApplyDiscountButtons() {
      const buttons = this.querySelectorAll(".js-apply-discount");
      for (const button of buttons) button.addEventListener("click", this.handleApplyDiscountClick.bind(this))
    }
    async handleApplyDiscountClick(event) {
      event.preventDefault();
      const button = event.currentTarget,
        code = button.dataset.discountCode;
      if (!(!code || button.dataset.discountApplying === "true")) {
        button.dataset.discountApplying = "true", showDiscountNotification(button.dataset.discountMessage);
        try {
          const root = window.Shopify?.routes?.root || "/";
          (await fetch(`${root}discount/${encodeURIComponent(code)}`, {
            method: "GET",
            headers: {
              "Content-Type": "application/json"
            }
          })).ok && (this.syncManualDiscountCode(code), document.dispatchEvent(new CustomEvent("cartaddsuccess", {
            detail: {
              openCart: !1,
              refreshCart: !0
            }
          })))
        } catch (error) {
          console.error("Discount apply error:", error)
        } finally {
          button.dataset.discountApplying = "false"
        }
      }
    }
    syncManualDiscountCode(code) {
      const normalizedCode = code.trim().toUpperCase(),
        discountCodeEls = document.querySelectorAll("manual-discount-code");
      for (const discountCodeEl of discountCodeEls)(discountCodeEl.dataset.discountCode || "").trim().toUpperCase() === normalizedCode && typeof discountCodeEl.markAsApplied == "function" && discountCodeEl.markAsApplied()
    }
    openImagePopup(button) {
      const imageUrl = button.dataset.popupImage,
        url = button.dataset.popupLink;
      this.modal.querySelector(".js-image-link").href = url, this.modal.querySelector(".js-image").src = imageUrl, this.modal.openImageModal()
    }
    startTimers() {
      this.querySelectorAll(".js-countdown-timer").forEach(timer => {
        const endDate = parseInt(timer.dataset.endDate) * 1e3;
        this.updateCountdown(timer, endDate);
        const intervalId = setInterval(() => {
          this.updateCountdown(timer, endDate, intervalId)
        }, 1e3)
      })
    }
    updateCountdown(timer, endDate, intervalId = null) {
      const now = Date.now(),
        diff = Math.max(0, endDate - now);
      if (diff === 0) {
        timer.style.display = "none", intervalId && clearInterval(intervalId);
        return
      }
      const hours = Math.floor(diff / 36e5),
        minutes = Math.floor(diff % 36e5 / 6e4),
        seconds = Math.floor(diff % 6e4 / 1e3);
      timer.querySelector(".js-countdown-placeholder").textContent = `${String(hours).padStart(2,"0")}:${String(minutes).padStart(2,"0")}:${String(seconds).padStart(2,"0")}`
    }
  }
  customElements.define("announcement-bar", AnnouncementBar)
}
if (!customElements.get("image-modal")) {
  class ImageModal extends HTMLElement {
    constructor() {
      super()
    }
    connectedCallback() {
      this.closeBtn = this.querySelector(".js-close-button"), this.closeBtn.addEventListener("click", this.closeImageModal.bind(this)), this.addEventListener("click", e => {
        e.target === this && this.closeImageModal()
      }), this.imageLink = this.querySelector(".js-image-link"), this.imageLink.addEventListener("click", e => this.handleImageLinkClick(e))
    }
    disconnectedCallback() {
      this.closeBtn.removeEventListener("click", this.closeImageModal.bind(this)), this.imageLink.removeEventListener("click", e => this.handleImageLinkClick(e))
    }
    handleImageLinkClick(e) {
      e.preventDefault(), this.imageLink.dataset.closePopup === "true" ? this.closeImageModal() : window.open(this.imageLink.href, "_self")
    }
    openImageModal() {
      this.opener = document.activeElement, this.style.pointerEvents = "auto", this.style.display = "block", this.style.opacity = 1, document.body.classList.add("overflow-hidden"), this.closeBtn?.focus(), this.escapeHandler = e => {
        e.key === "Escape" && this.closeImageModal()
      }, document.addEventListener("keydown", this.escapeHandler)
    }
    closeImageModal() {
      this.style.pointerEvents = "none", this.style.display = "none", this.style.opacity = 0, document.body.classList.remove("overflow-hidden"), this.escapeHandler && (document.removeEventListener("keydown", this.escapeHandler), this.escapeHandler = null), this.opener && document.contains(this.opener) && this.opener.focus(), this.opener = null
    }
  }
  customElements.define("image-modal", ImageModal)
}
//# sourceMappingURL=/cdn/shop/t/645/assets/announcement-bar.js.map?v=103373317416650318881787853780