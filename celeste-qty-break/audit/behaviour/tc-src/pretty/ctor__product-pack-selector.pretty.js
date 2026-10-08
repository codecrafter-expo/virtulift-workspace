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