// source: https://www.trueclassictees.com/cdn/shop/t/645/assets/product-colors.js?v=54070071139181070641787536196
if (!customElements.get("product-colors")) {
  class ProductColors extends HTMLElement {
    constructor() {
      super()
    }
    connectedCallback() {
      this.init(), this.setupToggleColors(), this.showMorePacksButton = this.querySelector(".curated-packs-show-more-button--tile"), this.showMorePacksButton && this.showMorePacksButton.addEventListener("click", this.showMorePacks.bind(this)), this.addEventListener("change", this.onChange.bind(this)), this.addEventListener("click", this.moreLessToggle.bind(this)), this.addEventListener("pointerdown", this.trackPackTileState)
    }
    disconnectedCallback() {
      this.showMorePacksButton && this.showMorePacksButton.removeEventListener("click", this.showMorePacks.bind(this)), this.removeEventListener("change", this.onChange.bind(this)), this.removeEventListener("click", this.moreLessToggle.bind(this)), this.removeEventListener("pointerdown", this.trackPackTileState)
    }
    showMorePacks() {
      const innerPacks = this.querySelector(".liquid-pdp__product-colors-buttons");
      innerPacks && (innerPacks.classList.toggle("colors-buttons-expanded"), this.showMorePacksButton && this.showMorePacksButton.setAttribute("aria-expanded", innerPacks.classList.contains("colors-buttons-expanded") ? "true" : "false"))
    }
    onChange(event) {
      const target = event.target;
      if (target.classList.contains("js-is-clearance")) {
        const productInfo = this.closest("product-info");
        productInfo && (productInfo.dataset.productClearance = "true")
      }
      publish(PUB_SUB_EVENTS.onPackColorsChange, {
        data: {
          event,
          target
        }
      })
    }
    moreLessToggle(event) {
      const target = event.target;
      if (target.classList.contains("js-hidden-swatches-toggle")) {
        const showMoreText = target.getAttribute("data-show-more-text"),
          showLessText = target.getAttribute("data-show-less-text"),
          wrapper = target.closest(".liquid-pdp__product-color-swatches-wrapper");
        if (wrapper) {
          wrapper.classList.toggle("showing-all-swatches");
          const isShowingAll = wrapper.classList.contains("showing-all-swatches");
          target.textContent = isShowingAll ? showLessText : showMoreText, target.setAttribute("aria-expanded", isShowingAll ? "true" : "false")
        }
      }
      this.resetSelectedPackTileGallery(event)
    }
    trackPackTileState(event) {
      const input = this.getPackTileInput(event.target);
      input && (input.dataset.wasCheckedBeforeClick = input.checked ? "true" : "false")
    }
    resetSelectedPackTileGallery(event) {
      const input = this.getPackTileInput(event.target);
      if (!input || input.dataset.wasCheckedBeforeClick !== "true") return;
      input.dataset.wasCheckedBeforeClick = "false";
      const productGallery = this.closest("product-info")?.querySelector("product-gallery");
      productGallery && typeof productGallery.goToPosition == "function" && productGallery.goToPosition(0)
    }
    getPackTileInput(target) {
      const input = target.closest?.(".liquid-pdp__product-colors-button")?.querySelector('input[type="radio"]');
      return !input || !input.name?.includes("curated-pack-selector") ? null : input
    }
    setupToggleColors() {
      const colorDisplay = this.querySelector("#color-display");
      if (!colorDisplay) return;
      const colorList = colorDisplay.getAttribute("data-color-list");
      if (!colorList) return;
      const colorCount = colorList.split(", ").reduce((acc, color) => (acc[color] = (acc[color] || 0) + 1, acc), {}),
        formattedColors = Object.entries(colorCount).map(([color, count]) => count > 1 ? `${count}x ${color}` : color).join(", ");
      if (Object.keys(colorCount).length > 2) {
        const uniqueColors = Object.keys(colorCount),
          remainingCount = uniqueColors.length - 2,
          shortDisplay = `${uniqueColors[0]}, ${uniqueColors[1]}`;
        let toggleLink = this.querySelector("#toggle-colors");
        toggleLink || (toggleLink = document.createElement("a"), toggleLink.id = "toggle-colors", toggleLink.href = "#", colorDisplay.insertAdjacentText("beforeend", " "), colorDisplay.insertAdjacentElement("afterend", toggleLink)), toggleLink.setAttribute("data-full-list", `${formattedColors} `), toggleLink.setAttribute("data-full-list-text", "Hide"), toggleLink.setAttribute("data-short-list", `${shortDisplay} `), toggleLink.setAttribute("data-short-list-text", `+${remainingCount} More`);
        const isExpanded = toggleLink.textContent === "Hide";
        isExpanded ? (colorDisplay.textContent = `${formattedColors} `, toggleLink.textContent = "Hide") : (colorDisplay.textContent = `${shortDisplay} `, colorDisplay.insertAdjacentText("beforeend", " "), toggleLink.textContent = `+${remainingCount} More`);
        const newToggleLink = toggleLink.cloneNode(!0);
        toggleLink.parentNode.replaceChild(newToggleLink, toggleLink), newToggleLink.setAttribute("role", "button"), newToggleLink.setAttribute("aria-expanded", isExpanded ? "true" : "false"), newToggleLink.addEventListener("click", event => {
          event.preventDefault();
          const isExpanded2 = newToggleLink.textContent === "Hide";
          isExpanded2 ? (colorDisplay.textContent = newToggleLink.getAttribute("data-short-list"), newToggleLink.textContent = newToggleLink.getAttribute("data-short-list-text")) : (colorDisplay.textContent = newToggleLink.getAttribute("data-full-list"), newToggleLink.textContent = newToggleLink.getAttribute("data-full-list-text")), newToggleLink.setAttribute("aria-expanded", isExpanded2 ? "false" : "true")
        })
      } else {
        colorDisplay.textContent = formattedColors;
        const existingToggle = this.querySelector("#toggle-colors");
        existingToggle && existingToggle.remove()
      }
    }
    init() {
      const swiperElement = this.querySelector(".js-swiper"),
        swiperNextButton = this.querySelector(".js-swiper-button-next"),
        swiperPrevButton = this.querySelector(".js-swiper-button-prev");
      if (!swiperElement) return;
      const swiperSlides = swiperElement.querySelectorAll(".swiper-slide");
      if (!swiperSlides) return;
      const totalSlides = swiperSlides.length,
        swiper = new Swiper(swiperElement, {
          slidesPerView: "auto",
          slideToClickedSlide: !0,
          navigation: {
            nextEl: swiperNextButton,
            prevEl: swiperPrevButton
          },
          on: {
            afterInit: () => {
              const checkedInput = swiperElement.querySelector("label:has(input:checked)");
              if (checkedInput) {
                const checkedSlide = checkedInput.closest(".swiper-slide");
                if (checkedSlide) {
                  const slideIndex = Array.from(swiperElement.querySelectorAll(".swiper-slide")).indexOf(checkedSlide);
                  setTimeout(() => {
                    swiperElement.swiper.slideTo(slideIndex, 0)
                  }, 100)
                }
              }
              setTimeout(() => {
                swiperNextButton.classList.remove("loading"), swiperPrevButton.classList.remove("loading")
              }, 100)
            }
          }
        });
      window.enablePdpDesktopSwiperMousewheel(swiper)
    }
  }
  customElements.define("product-colors", ProductColors)
}
//# sourceMappingURL=/cdn/shop/t/645/assets/product-colors.js.map?v=54070071139181070641787536196