// source: https://www.trueclassictees.com/cdn/shop/t/645/assets/custom-pack.js?v=180645067188464109571783968354
if (!customElements.get("t-custom-pack")) {
  let escapeHtml2 = function(str) {
      return String(str).replace(/[&<>"']/g, function(c) {
        return {
          "&": "&amp;",
          "<": "&lt;",
          ">": "&gt;",
          '"': "&quot;",
          "'": "&#39;"
        } [c]
      })
    },
    escapeAttr2 = function(str) {
      return String(str).replace(/"/g, "&quot;")
    },
    toComputedColor2 = function(input) {
      if (!input) return "";
      const probe = document.createElement("span");
      if (probe.style.color = "transparent", probe.style.color = input, !probe.style.color) return "";
      document.body.appendChild(probe);
      const computed = getComputedStyle(probe).color;
      return document.body.removeChild(probe), computed
    },
    isWhiteColor2 = function(input) {
      const parts = toComputedColor2(input).match(/\d+(\.\d+)?/g);
      if (!parts || parts.length < 3) return !1;
      const [r, g, b] = parts.map(Number);
      return r >= 245 && g >= 245 && b >= 245
    },
    resolveShirtFill2 = function(swatchBg) {
      return swatchBg ? isWhiteColor2(swatchBg) ? WHITE_FALLBACK : swatchBg : DEFAULT_SHIRT_FILL
    };
  var escapeHtml = escapeHtml2,
    escapeAttr = escapeAttr2,
    toComputedColor = toComputedColor2,
    isWhiteColor = isWhiteColor2,
    resolveShirtFill = resolveShirtFill2;
  class TCustomPack extends HTMLElement {
    constructor() {
      super()
    }
    connectedCallback() {
      this.overlay = this.querySelector("[data-fs-overlay]"), this.slotsGrid = this.querySelector("[data-slots-grid]"), this.countDisplay = this.querySelector("[data-slot-count-display]"), this.confirmBtn = this.querySelector("[data-fs-confirm]"), this.confirmText = this.querySelector("[data-fs-confirm-text]"), this.shirtIconHtml = this.querySelector("[data-shirt-icon]")?.innerHTML || "", this.pencilIconHtml = this.querySelector("[data-pencil-icon]")?.innerHTML || "", this.slotCount = Number(this.dataset.slotCount) || 6, this.activeSlotIndex = null, this.productInfo = this.closest("product-info"), this.slotStyles = [], this.boundHandleClick = this.handleClick.bind(this), this.boundHandleChange = this.handleChange.bind(this), this.boundHandleCartAdd = this.handleCartAddSuccess.bind(this), this.boundHandleSheetKeydown = this.handleSheetKeydown.bind(this), this.addEventListener("click", this.boundHandleClick), this.addEventListener("change", this.boundHandleChange), document.addEventListener("cartaddsuccess", this.boundHandleCartAdd), this.boundHandleModalVariantChange = this.handleModalVariantChange.bind(this), this.boundHandleModalSwatchChange = this.handleModalSwatchChange.bind(this);
      const modalVariantSelects = this.querySelector("variant-selects");
      modalVariantSelects && modalVariantSelects.addEventListener("change", this.boundHandleModalVariantChange, !0);
      const modalProductColors = this.querySelector("product-colors");
      modalProductColors && modalProductColors.addEventListener("change", this.boundHandleModalSwatchChange, !0), this.renderSlots(), this.syncConfirmState(), this.observeHeaderCta()
    }
    observeHeaderCta() {
      this.headerCta = this.querySelector("[data-tcp-header-cta]"), !(!this.headerCta || typeof IntersectionObserver > "u") && (this.headerCtaObserver = new IntersectionObserver(entries => {
        entries.forEach(entry => {
          if (!entry.isIntersecting) {
            entry.target.classList.remove("is-visible");
            return
          }
          entry.target.classList.remove("is-visible"), entry.target.offsetWidth, entry.target.classList.add("is-visible")
        })
      }, {
        threshold: .5
      }), this.headerCtaObserver.observe(this.headerCta))
    }
    shakeSlotsGrid() {
      this.slotsGrid && (this.slotsGrid.classList.remove("is-shaking"), this.slotsGrid.offsetWidth, this.slotsGrid.classList.add("is-shaking"))
    }
    disconnectedCallback() {
      this.removeEventListener("click", this.boundHandleClick), this.removeEventListener("change", this.boundHandleChange), document.removeEventListener("cartaddsuccess", this.boundHandleCartAdd), this.headerCtaObserver && (this.headerCtaObserver.disconnect(), this.headerCtaObserver = null);
      const modalVariantSelects = this.querySelector("variant-selects");
      modalVariantSelects && this.boundHandleModalVariantChange && modalVariantSelects.removeEventListener("change", this.boundHandleModalVariantChange, !0);
      const modalProductColors = this.querySelector("product-colors");
      modalProductColors && this.boundHandleModalSwatchChange && modalProductColors.removeEventListener("change", this.boundHandleModalSwatchChange, !0)
    }
    handleModalVariantChange(event) {
      event.stopImmediatePropagation(), this.refreshModalSwatchAvailability(), queueMicrotask(() => this.syncConfirmState())
    }
    handleModalSwatchChange(event) {
      event.stopImmediatePropagation(), this.refreshModalSizeAvailability(), this.refreshModalGallery(), this.refreshModalColorDisplay(), queueMicrotask(() => this.syncConfirmState())
    }
    refreshModalColorDisplay() {
      const display = this.querySelector("[data-tcp-modal-color-display]");
      if (!display) return;
      const swatchInput = this.getModalSelectedSwatchInput();
      if (!swatchInput) {
        display.textContent = "";
        return
      }
      const label = swatchInput.closest("label"),
        color = swatchInput.dataset.colorList || label?.getAttribute("aria-label") || swatchInput.getAttribute("aria-label") || "";
      display.textContent = color
    }
    refreshModalSizeAvailability() {
      const swatchInput = this.getModalSelectedSwatchInput();
      if (!swatchInput) return;
      const handle = swatchInput.value,
        single = this.productInfo?.jsonData?.singles_data_json?.find(p => p.handle === handle);
      if (!single) return;
      const vs = this.getModalVariantSelects();
      vs && vs.querySelectorAll('input[type="radio"]').forEach(input => {
        const available = single.variants?.find(v => v.title === input.value)?.available === !0;
        input.classList.toggle("disabled", !available)
      })
    }
    refreshModalSwatchAvailability() {
      const size = this.getModalSelectedSize();
      if (!size) return;
      const singles = this.productInfo?.jsonData?.singles_data_json;
      Array.isArray(singles) && (this.querySelectorAll(".liquid-pdp__product-color-swatch input").forEach(input => {
        const handle = input.value,
          single = singles.find(p => p.handle === handle);
        if (!single) return;
        const available = single.variants?.find(v => v.title === size)?.available === !0;
        input.classList.toggle("disabled", !available), input.dataset.disabled = available ? "false" : "true"
      }), this.sortModalSwatchesByAvailability())
    }
    sortModalSwatchesByAvailability() {
      this.querySelectorAll(".liquid-pdp__product-color-swatches-wrapper").forEach(wrapper => {
        const labels = Array.from(wrapper.querySelectorAll(".liquid-pdp__product-color-swatch"));
        if (!labels.length) return;
        const swatchLimit = Number(wrapper.dataset.swatchLimit) || 9;
        labels.sort((a, b) => {
          const aDisabled = a.querySelector("input")?.classList.contains("disabled"),
            bDisabled = b.querySelector("input")?.classList.contains("disabled");
          return Number(aDisabled) - Number(bDisabled)
        }), labels.forEach((label, index) => {
          label.classList.toggle("liquid-pdp__product-color-swatch--hidden", index >= swatchLimit), wrapper.appendChild(label)
        });
        const toggle = wrapper.querySelector(".liquid-pdp__singles-swatches__toggle");
        toggle && (wrapper.appendChild(toggle), this.syncModalSwatchToggle(wrapper, labels, toggle))
      })
    }
    syncModalSwatchToggle(wrapper, labels, toggle) {
      if (!labels.some(label => {
          const input = label.querySelector("input");
          return label.classList.contains("liquid-pdp__product-color-swatch--hidden") && !input?.classList.contains("disabled")
        })) {
        toggle.classList.add("hide"), wrapper.classList.remove("showing-all-swatches");
        const showMoreText = toggle.getAttribute("data-show-more-text");
        showMoreText && (toggle.textContent = showMoreText);
        return
      }
      toggle.classList.remove("hide");
      const text = wrapper.classList.contains("showing-all-swatches") ? toggle.getAttribute("data-show-less-text") : toggle.getAttribute("data-show-more-text");
      text && (toggle.textContent = text)
    }
    handleClick(event) {
      if (event.target.closest("[data-tcp-header-cta]")) {
        this.shakeSlotsGrid();
        return
      }
      if (event.target.closest("[data-slot-remove]")) {
        event.stopPropagation();
        const filled = event.target.closest("[data-slot-filled]");
        filled && this.removeSlot(Number(filled.dataset.slotIndex));
        return
      }
      const filledSlot = event.target.closest("[data-slot-filled]");
      if (filledSlot) {
        this.openSheet(Number(filledSlot.dataset.slotIndex), "edit");
        return
      }
      const emptySlot = event.target.closest("[data-slot-empty]");
      if (emptySlot) {
        this.openSheet(Number(emptySlot.dataset.slotIndex), "add");
        return
      }
      if (event.target.closest("[data-fs-confirm]")) {
        this.confirmSelection();
        return
      }
      if (event.target.closest("[data-fs-close]")) {
        this.closeSheet();
        return
      }
      event.target === this.overlay && this.closeSheet()
    }
    handleChange() {
      queueMicrotask(() => this.syncConfirmState())
    }
    handleCartAddSuccess() {
      this.getBundleSelections().length === 0 && (this.slotStyles = [], this.renderSlots())
    }
    getProductForm() {
      return this.productInfo?.querySelector("product-form") || null
    }
    getMainSubmitButton() {
      return this.productInfo?.querySelector('product-form form button[type="submit"]') || null
    }
    getBundleSelections() {
      return this.productInfo ? (Array.isArray(this.productInfo.bundleSelections) || (this.productInfo.bundleSelections = []), this.productInfo.bundleSelections) : []
    }
    getModalVariantSelects() {
      return this.querySelector("variant-selects")
    }
    getModalSelectedSize() {
      const vs = this.getModalVariantSelects();
      return vs ? Array.from(vs.querySelectorAll("input:checked")).map(input => input.value).join(" / ") : ""
    }
    getModalSelectedSwatchInput() {
      return this.querySelector(".liquid-pdp__product-color-swatch input:checked") || null
    }
    getModalGallery() {
      return this.querySelector("product-gallery")
    }
    refreshModalGallery() {
      const gallery = this.getModalGallery();
      if (!gallery || typeof gallery.updateGalleryMedia != "function") return;
      if (!gallery.swiper) {
        requestAnimationFrame(() => this.refreshModalGallery());
        return
      }
      const swatchInput = this.getModalSelectedSwatchInput();
      if (!swatchInput) return;
      const handle = swatchInput.value,
        single = this.productInfo?.jsonData?.singles_data_json?.find(p => p.handle === handle);
      !single || !Array.isArray(single.media) || !single.media.length || gallery.updateGalleryMedia(single.media, single.carousel_video || null, this.productInfo?.jsonData?.video_data || null, null)
    }
    getMainSelectedSize() {
      const main = Array.from(document.querySelectorAll("variant-selects")).find(el => !el.closest("t-custom-pack") && el.style.display !== "none");
      return main ? Array.from(main.querySelectorAll("input:checked")).map(input => input.value).join(" / ") : ""
    }
    getMainSelectedSize() {
      if (!this.productInfo) return "";
      const mainVariantSelects = Array.from(this.productInfo.querySelectorAll("variant-selects")).find(el => !el.closest("t-custom-pack") && el.style.display !== "none");
      return mainVariantSelects ? Array.from(mainVariantSelects.querySelectorAll("input:checked")).map(input => input.value).join(" / ") : ""
    }
    setModalCheckedSize(size) {
      const vs = this.getModalVariantSelects();
      if (!vs || !size) return !1;
      const radios = Array.from(vs.querySelectorAll('input[type="radio"]'));
      let matched = !1;
      return radios.forEach(input => {
        const isMatch = input.value === size;
        input.checked = isMatch, isMatch && (matched = !0)
      }), matched
    }
    clearModalCheckedSize() {
      const vs = this.getModalVariantSelects();
      vs && vs.querySelectorAll('input[type="radio"]:checked').forEach(input => {
        input.checked = !1
      })
    }
    buildSelectionFromModal() {
      if (!this.productInfo) return null;
      const swatchInput = this.getModalSelectedSwatchInput();
      if (!swatchInput) return null;
      const handle = swatchInput.value,
        singles = this.productInfo.jsonData?.singles_data_json,
        single = Array.isArray(singles) ? singles.find(p => p.handle === handle) : null;
      if (!single) return null;
      const size = this.getModalSelectedSize();
      if (!size) return null;
      const variant = single.variants?.find(v => v.title === size);
      if (!variant || !variant.available) return null;
      const colorList = swatchInput.dataset.colorList,
        color = colorList && colorList.split(",")[0].trim() || single.title || "Selected color";
      return {
        id: variant.id,
        title: variant.title,
        color,
        handle
      }
    }
    isVariantReady() {
      return this.buildSelectionFromModal() !== null
    }
    syncConfirmState() {
      if (!this.confirmBtn) return;
      const ready = this.isVariantReady(),
        readyLabel = this.activeMode === "edit" ? "Update" : "Add to Bundle";
      ready ? (this.confirmBtn.disabled = !1, this.confirmBtn.setAttribute("aria-disabled", "false"), this.confirmText && (this.confirmText.textContent = readyLabel)) : (this.confirmBtn.disabled = !0, this.confirmBtn.setAttribute("aria-disabled", "true"), this.confirmText && (this.confirmText.textContent = "Select a size"))
    }
    confirmSelection() {
      if (!this.productInfo) return;
      const selection = this.buildSelectionFromModal();
      if (!selection) return;
      this.productInfo.dataset.bundleMode !== "true" && (typeof this.productInfo.enterBundleMode == "function" ? this.productInfo.enterBundleMode() : typeof this.productInfo.setBundleMode == "function" && this.productInfo.setBundleMode(!0));
      const swatchBg = this.getSelectedSwatchBackground();
      this.activeMode === "edit" && typeof this.activeSlotIndex == "number" ? this.replaceSelectionAt(this.activeSlotIndex, selection, swatchBg) : this.appendSelection(selection, swatchBg), this.closeSheet()
    }
    appendSelection(selection, swatchBg) {
      const selections = this.getBundleSelections(),
        bundleLimit = this.productInfo.bundleLimit || this.slotCount;
      selections.length >= bundleLimit || (selections.push(selection), this.slotStyles.push(swatchBg), this.productInfo.bundleSelections = selections, typeof this.productInfo.updateBundleModeUi == "function" && this.productInfo.updateBundleModeUi(), this.renderSlots())
    }
    applyMainSizeToAllSlots(size) {
      if (!size) return;
      const selections = this.getBundleSelections();
      if (!selections.length) return;
      const singles = this.productInfo?.jsonData?.singles_data_json;
      if (!Array.isArray(singles)) return;
      let updatedCount = 0;
      const updated = selections.map(selection => {
        const single = selection.handle && singles.find(p => p.handle === selection.handle) || singles.find(p => p.variants?.some(v => v.id === selection.id));
        if (!single) return selection;
        const variant = single.variants.find(v => v.title === size);
        return variant ? variant.id === selection.id ? selection : (updatedCount += 1, {
          id: variant.id,
          title: variant.title,
          color: selection.color,
          handle: selection.handle || single.handle
        }) : selection.id == null && selection.title === size ? selection : (updatedCount += 1, {
          id: null,
          title: size,
          color: selection.color,
          handle: selection.handle || single.handle
        })
      });
      updatedCount && (this.productInfo.bundleSelections = updated, typeof this.productInfo.updateBundleModeUi == "function" && this.productInfo.updateBundleModeUi(), this.renderSlots())
    }
    replaceSelectionAt(index, selection, swatchBg) {
      const selections = this.getBundleSelections();
      index < 0 || index >= selections.length || (selections[index] = selection, this.slotStyles[index] = swatchBg, this.productInfo.bundleSelections = selections, typeof this.productInfo.updateBundleModeUi == "function" && this.productInfo.updateBundleModeUi(), this.renderSlots())
    }
    getSelectedSwatchBackground() {
      const checked = this.querySelector(".liquid-pdp__product-color-swatch input:checked");
      if (!checked) return "";
      const colorEl = checked.closest(".liquid-pdp__product-color-swatch")?.querySelector(".color");
      return colorEl?.style.background || colorEl?.style.backgroundColor || ""
    }
    removeSlot(index) {
      const selections = this.getBundleSelections();
      index < 0 || index >= selections.length || (selections.splice(index, 1), this.slotStyles.splice(index, 1), this.productInfo.bundleSelections = selections, typeof this.productInfo.updateBundleModeUi == "function" && this.productInfo.updateBundleModeUi(), this.renderSlots())
    }
    handleSheetKeydown(event) {
      event.key === "Escape" && this.closeSheet()
    }
    openSheet(slotIndex, mode = "add") {
      this.activeSlotIndex = slotIndex, this.activeMode = mode, this.sheetOpener = document.activeElement, this.overlay.dataset.open = "true", this.overlay.setAttribute("aria-hidden", "false"), this.overlay.removeAttribute("inert"), document.body.style.overflow = "hidden", document.addEventListener("keydown", this.boundHandleSheetKeydown), this.productInfo && this.productInfo.dataset.bundleMode !== "true" && (typeof this.productInfo.enterBundleMode == "function" ? this.productInfo.enterBundleMode() : typeof this.productInfo.setBundleMode == "function" && this.productInfo.setBundleMode(!0));
      const slotSize = this.getBundleSelections()[slotIndex]?.title || this.getMainSelectedSize();
      slotSize ? this.setModalCheckedSize(slotSize) : this.clearModalCheckedSize(), mode === "edit" && this.preselectModalSingleForSlot(slotIndex), this.refreshModalSizeAvailability(), this.refreshModalSwatchAvailability(), this.refreshModalGallery(), this.refreshModalColorDisplay(), this.syncConfirmState(), requestAnimationFrame(() => {
        this.overlay.querySelector("[data-fs-close]")?.focus({
          preventScroll: !0
        })
      })
    }
    preselectModalSingleForSlot(slotIndex) {
      const selection = this.getBundleSelections()[slotIndex];
      if (!selection) return;
      const handle = selection.handle || this.findSingleHandleForVariantId(selection.id);
      if (!handle) return;
      const swatchInput = this.querySelector(`.liquid-pdp__product-color-swatch input[value="${handle}"]`);
      swatchInput && (swatchInput.checked || (this.expandSwatchWrapperIfHidden(swatchInput), swatchInput.checked = !0))
    }
    findSingleHandleForVariantId(variantId) {
      const singles = this.productInfo?.jsonData?.singles_data_json;
      return Array.isArray(singles) && singles.find(p => p.variants?.some(v => v.id === variantId))?.handle || null
    }
    expandSwatchWrapperIfHidden(swatchInput) {
      const label = swatchInput.closest(".liquid-pdp__product-color-swatch");
      if (!label?.classList.contains("liquid-pdp__product-color-swatch--hidden")) return;
      const wrapper = label.closest(".liquid-pdp__product-color-swatches-wrapper");
      if (!wrapper || wrapper.classList.contains("showing-all-swatches")) return;
      wrapper.classList.add("showing-all-swatches");
      const toggle = wrapper.querySelector(".liquid-pdp__singles-swatches__toggle");
      if (toggle) {
        const showLessText = toggle.getAttribute("data-show-less-text");
        showLessText && (toggle.textContent = showLessText)
      }
    }
    closeSheet() {
      this.activeSlotIndex = null, this.activeMode = null, this.overlay.dataset.open = "false", this.overlay.setAttribute("aria-hidden", "true"), this.overlay.setAttribute("inert", ""), document.body.style.overflow = "", document.removeEventListener("keydown", this.boundHandleSheetKeydown), this.sheetOpener && document.contains(this.sheetOpener) && this.sheetOpener.focus({
        preventScroll: !0
      }), this.sheetOpener = null
    }
    renderSlots() {
      if (!this.slotsGrid) return;
      const selections = this.getBundleSelections(),
        filled = selections.length;
      this.countDisplay && (this.countDisplay.textContent = `${filled} / ${this.slotCount}`);
      let html = "";
      for (let i = 0; i < this.slotCount; i++) i < filled ? html += this.renderFilledSlot(i, selections[i], this.slotStyles[i] || "") : html += this.renderEmptySlot(i);
      this.slotsGrid.innerHTML = html, typeof this.productInfo?.syncMainSizeFromBundle == "function" && this.productInfo.syncMainSizeFromBundle(), typeof this.productInfo?.updateBundleGalleryFromSelections == "function" && this.productInfo.updateBundleGalleryFromSelections()
    }
    renderFilledSlot(index, selection, bg) {
      const sizeRaw = selection?.title || "",
        size = escapeHtml2(sizeRaw),
        color = escapeHtml2(selection?.color || ""),
        imgUrl = this.getSlotImageUrl(selection),
        fill = resolveShirtFill2(bg),
        shirtSvg = this.shirtIconHtml.replaceAll("__TCP_FILL__", escapeAttr2(fill)),
        mediaHtml = imgUrl ? `<img class="t-custom-pack__slot-image" src="${escapeAttr2(imgUrl)}" alt="${color}" loading="lazy" />` : `<span class="t-custom-pack__slot-shirt">${shirtSvg}</span>`,
        sizeSpan = sizeRaw ? `<span class="t-custom-pack__slot-size">${size}</span>` : "",
        available = !sizeRaw || (this.productInfo?.isSelectionAvailable?.(selection) ?? !0),
        unavailableClass = available ? "" : " t-custom-pack__slot--unavailable",
        strikethrough = available ? "" : '<span class="t-custom-pack__slot-strikethrough" aria-hidden="true"></span>';
      return `
        <button
          type="button"
          class="t-custom-pack__slot t-custom-pack__slot--filled${sizeRaw?"":" t-custom-pack__slot--sizeless"}${imgUrl?" t-custom-pack__slot--has-image":""}${unavailableClass}"
          data-slot-filled
          data-slot-index="${index}"
          aria-label="Edit slot ${index+1}"
        >
          ${mediaHtml}
          ${strikethrough}
          <!-- Remove button kept commented for easy re-enable.
            <div class="t-custom-pack__slot-actions">
              <button
                type="button"
                class="t-custom-pack__slot-action t-custom-pack__slot-action--remove"
                data-slot-remove
                aria-label="Remove slot ${index+1}"
              >&#10005;</button>
            </div>
          -->
          <span class="t-custom-pack__slot-hover" aria-hidden="true">
            <span class="t-custom-pack__slot-hover-button">
              <span class="t-custom-pack__slot-hover-icon">${this.pencilIconHtml}</span>
            </span>
          </span>
          <div class="t-custom-pack__slot-text">
            <span class="t-custom-pack__slot-color">${color}</span>
            ${sizeSpan}
          </div>
        </button>`
    }
    getSlotImageUrl(selection) {
      const handle = selection?.handle;
      if (!handle) return "";
      const singles = this.productInfo?.jsonData?.singles_data_json;
      if (!Array.isArray(singles)) return "";
      const media = singles.find(p => p.handle === handle)?.media;
      if (!Array.isArray(media) || !media.length) return "";
      const src = (media[1] || media[0])?.src;
      if (!src) return "";
      const sep = src.includes("?") ? "&" : "?";
      return `${src}${sep}width=400`
    }
    renderEmptySlot(index) {
      const slotNumber = index + 1;
      return `
        <button
          type="button"
          class="t-custom-pack__slot t-custom-pack__slot--empty"
          data-slot-empty
          data-slot-index="${index}"
          aria-label="Add shirt to slot ${slotNumber}"
        >
          <span class="t-custom-pack__slot-plus">+</span>
        </button>`
    }
  }
  const WHITE_FALLBACK = "#d4d4d4",
    DEFAULT_SHIRT_FILL = "#9a9088";
  customElements.define("t-custom-pack", TCustomPack)
}
//# sourceMappingURL=/cdn/shop/t/645/assets/custom-pack.js.map?v=180645067188464109571783968354