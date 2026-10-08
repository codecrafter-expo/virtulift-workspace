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