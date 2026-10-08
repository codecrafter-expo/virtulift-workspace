class MobileBottomBar extends HTMLElement {
  modalId = null;
  constructor() {
    super(), this.shopAllAnchor = this.querySelector("a[data-open-mobile-menu]"), this.appAnchor = this.querySelector("a[data-open-app-page]"), this.insidersAnchor = this.querySelector("a[data-open-insiders]"), this.saveAnchor = this.querySelector("a[data-open-recart]"), this.saveAnchor && (this.modalId = this.saveAnchor.dataset.recartModalId), this.miniCartAnchor = this.querySelector("a[data-open-mini-cart]")
  }
  connectedCallback() {
    this.shopAllAnchor.addEventListener("click", this.openShopAll.bind(this)), this.saveAnchor && (this.checkIfAlreadySubscribed(), this.saveAnchor.addEventListener("click", this.openSave.bind(this))), this.appAnchor.addEventListener("click", this.openApp.bind(this)), this.insidersAnchor && this.insidersAnchor.addEventListener("click", this.openInsiders.bind(this)), this.miniCartAnchor && this.miniCartAnchor.addEventListener("click", this.openMiniCart.bind(this))
  }
  disconnectedCallback() {
    this.shopAllAnchor.removeEventListener("click", this.openShopAll.bind(this)), this.saveAnchor && this.saveAnchor.removeEventListener("click", this.openSave.bind(this)), this.appAnchor.removeEventListener("click", this.openApp.bind(this)), this.insidersAnchor && this.insidersAnchor.removeEventListener("click", this.openInsiders.bind(this)), this.miniCartAnchor && this.miniCartAnchor.removeEventListener("click", this.openMiniCart.bind(this))
  }
  openShopAll(event) {
    event.preventDefault();
    const hamburger = document.querySelector("#primary-nav-toggle");
    hamburger && hamburger.click()
  }
  openSave(event) {
    event.preventDefault(), window._recart.showOptinTool(this.modalId, {
      force: !0
    })
  }
  checkIfAlreadySubscribed() {
    let attempts = 0;
    const checkInterval = setInterval(() => {
      attempts++, localStorage.getItem("rivo_cashback_profile") ? (clearInterval(checkInterval), this.saveAnchor.style.display = "none") : attempts > 10 && clearInterval(checkInterval)
    }, 200)
  }
  openApp(event) {
    event.preventDefault();
    const iosUrl = "https://apps.apple.com/us/app/true-classic/id1590039576",
      androidUrl = "https://play.google.com/store/apps/details?id=co.tapcart.app.id_uAGoYMR3CG&hl",
      userAgent = navigator.userAgent || navigator.vendor || window.opera,
      platform = navigator.platform;
    if (/android/i.test(userAgent)) {
      window.open(androidUrl, "_blank").focus();
      return
    }
    if (/iPad|iPhone|iPod/.test(userAgent) && !window.MSStream) {
      window.open(iosUrl, "_blank").focus();
      return
    }
    if (platform.includes("Win")) {
      window.open(iosUrl, "_blank").focus();
      return
    }
    if (platform.includes("Mac")) {
      window.open(iosUrl, "_blank").focus();
      return
    }
    if (platform.includes("Linux")) {
      window.open(iosUrl, "_blank").focus();
      return
    }
  }
  openInsiders(event) {
    event.preventDefault(), this.insidersAnchor.dataset.userIsInsider === "true" ? window.location.href = "#rivo-manage-membership" : window.location.href = this.insidersAnchor.href
  }
  openMiniCart(event) {
    event.preventDefault(), document.querySelector("#cart-icon-bubble").click()
  }
}