class GeneralModal extends HTMLElement {
  connectedCallback() {
    const trigger = this.querySelector(".js-modal-trigger");
    trigger && trigger.addEventListener("click", () => this.openModal())
  }
  openModal() {
    const contentDiv = this.querySelector(".general-modal-content");
    !contentDiv || this.querySelector(".js-modal-trigger").classList.contains("js-product-star-rating") || customElements.whenDefined("dynamic-modal").then(() => {
      const DynamicModalClass = customElements.get("dynamic-modal");
      if (!DynamicModalClass || typeof DynamicModalClass.getInstance != "function") return;
      const modal = DynamicModalClass.getInstance(),
        modalContent = modal.querySelector(".dynamic-modal__content");
      modalContent && (modalContent.innerHTML = contentDiv.innerHTML, modal.open())
    })
  }
}