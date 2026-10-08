// source: https://www.trueclassictees.com/cdn/shop/t/645/assets/global.js?v=15453002229215752321790891018
typeof window.TC_CLEARANCE_CONFIG > "u" && (window.TC_CLEARANCE_CONFIG = {
  mode: "quantity",
  savingsMessageHtml: "",
  selectTag: "",
  selectPercentage: 40,
  baseTag: "",
  basePercentage: 25,
  tiers: [{
    quantity: 1,
    percentage: 25
  }, {
    quantity: 3,
    percentage: 40
  }]
}), typeof isClearanceTagMode != "function" && (window.isClearanceTagMode = function() {
  return (window.TC_CLEARANCE_CONFIG?.mode || "quantity") === "tag"
}), typeof getClearanceDiscountTierList != "function" && (window.getClearanceDiscountTierList = function() {
  const tiers = window.TC_CLEARANCE_CONFIG?.tiers;
  return !Array.isArray(tiers) || !tiers.length ? [{
    quantity: 1,
    percentage: 25
  }] : tiers
}), typeof getClearanceBaseDiscount != "function" && (window.getClearanceBaseDiscount = function() {
  return Number(window.TC_CLEARANCE_CONFIG?.basePercentage ?? 25)
}), typeof resolveClearanceDiscount != "function" && (window.resolveClearanceDiscount = function(options) {
  const {
    hasSelectTag = !1, hasBaseTag = !1, count = 0, isClearance = !0
  } = options || {};
  if (isClearanceTagMode()) return hasSelectTag ? Number(window.TC_CLEARANCE_CONFIG?.selectPercentage ?? 40) : hasBaseTag ? getClearanceBaseDiscount() : 0;
  if (!isClearance) return 0;
  let percentage = getClearanceBaseDiscount();
  for (const tier of getClearanceDiscountTierList()) count >= tier.quantity && (percentage = Number(tier.percentage));
  return percentage
});
var Shopify = Shopify || {};
Shopify.money_format = "${{amount}}", Shopify.formatMoney = function(cents, format) {
  typeof cents == "string" && (cents = cents.replace(".", ""));
  let value = "";
  const placeholderRegex = /\{\{\s*(\w+)\s*\}\}/,
    formatString = format || this.money_format;

  function defaultOption(opt, def) {
    return typeof opt > "u" ? def : opt
  }

  function formatWithDelimiters(number, precision, thousands, decimal) {
    if (precision = defaultOption(precision, 2), thousands = defaultOption(thousands, ","), decimal = defaultOption(decimal, "."), isNaN(number) || number == null) return 0;
    number = (number / 100).toFixed(precision);
    const parts = number.split("."),
      dollars = parts[0].replace(/(\d)(?=(\d\d\d)+(?!\d))/g, "$1" + thousands),
      cents2 = parts[1] ? decimal + parts[1] : "";
    return dollars + cents2
  }
  return formatString.match(placeholderRegex)[1] && (value = formatWithDelimiters(cents, 2)), formatString.replace(placeholderRegex, value)
}, window.enablePdpDesktopSwiperMousewheel = function(swiper) {
  if (!document.body.classList.contains("template-product") || !swiper?.mousewheel) return;
  const desktopMedia = window.matchMedia("(min-width: 769px)"),
    syncMousewheel = () => {
      if (desktopMedia.matches) {
        swiper.mousewheel.enable();
        return
      }
      swiper.mousewheel.disable()
    };
  swiper.params.mousewheel.forceToAxis = !0, swiper.params.mousewheel.releaseOnEdges = !0, syncMousewheel(), desktopMedia.addEventListener("change", syncMousewheel), swiper.once("destroy", () => desktopMedia.removeEventListener("change", syncMousewheel))
};

function getFocusableElements(container) {
  return Array.from(container.querySelectorAll("summary, a[href], button:enabled, [tabindex]:not([tabindex^='-']), [draggable], area, input:not([type=hidden]):enabled, select:enabled, textarea:enabled, object, iframe"))
}
class SectionId {
  static #separator = "__";
  static parseId(qualifiedSectionId) {
    return qualifiedSectionId.split(SectionId.#separator)[0]
  }
  static parseSectionName(qualifiedSectionId) {
    return qualifiedSectionId.split(SectionId.#separator)[1]
  }
  static getIdForSection(sectionId, sectionName) {
    return `${sectionId}${SectionId.#separator}${sectionName}`
  }
}
class HTMLUpdateUtility {
  static viewTransition(oldNode, newContent, preProcessCallbacks = [], postProcessCallbacks = []) {
    preProcessCallbacks?.forEach(callback => callback(newContent));
    const newNodeWrapper = document.createElement("div");
    HTMLUpdateUtility.setInnerHTML(newNodeWrapper, newContent.outerHTML);
    const newNode = newNodeWrapper.firstChild,
      uniqueKey = Date.now();
    oldNode.querySelectorAll("[id], [form]").forEach(element => {
      element.id && (element.id = `${element.id}-${uniqueKey}`), element.form && element.setAttribute("form", `${element.form.getAttribute("id")}-${uniqueKey}`)
    }), oldNode.parentNode.insertBefore(newNode, oldNode), oldNode.style.display = "none", postProcessCallbacks?.forEach(callback => callback(newNode)), setTimeout(() => oldNode.remove(), 500)
  }
  static setInnerHTML(element, html) {
    element.innerHTML = html, element.querySelectorAll("script").forEach(oldScriptTag => {
      const newScriptTag = document.createElement("script");
      Array.from(oldScriptTag.attributes).forEach(attribute => {
        newScriptTag.setAttribute(attribute.name, attribute.value)
      }), newScriptTag.appendChild(document.createTextNode(oldScriptTag.innerHTML)), oldScriptTag.parentNode.replaceChild(newScriptTag, oldScriptTag)
    })
  }
}
document.querySelectorAll('[id^="Details-"] summary').forEach(summary => {
  summary.setAttribute("role", "button"), summary.setAttribute("aria-expanded", summary.parentNode.hasAttribute("open")), summary.nextElementSibling.getAttribute("id") && summary.setAttribute("aria-controls", summary.nextElementSibling.id), summary.addEventListener("click", event => {
    event.currentTarget.setAttribute("aria-expanded", !event.currentTarget.closest("details").hasAttribute("open"))
  }), !summary.closest("header-drawer, menu-drawer") && summary.parentElement.addEventListener("keyup", onKeyUpEscape)
});
const trapFocusHandlers = {};

function trapFocus(container, elementToFocus = container) {
  var elements = getFocusableElements(container),
    first = elements[0],
    last = elements[elements.length - 1];
  removeTrapFocus(), trapFocusHandlers.focusin = event => {
    event.target !== container && event.target !== last && event.target !== first || document.addEventListener("keydown", trapFocusHandlers.keydown)
  }, trapFocusHandlers.focusout = function() {
    document.removeEventListener("keydown", trapFocusHandlers.keydown)
  }, trapFocusHandlers.keydown = function(event) {
    event.code.toUpperCase() === "TAB" && (event.target === last && !event.shiftKey && (event.preventDefault(), first.focus()), (event.target === container || event.target === first) && event.shiftKey && (event.preventDefault(), last.focus()))
  }, document.addEventListener("focusout", trapFocusHandlers.focusout), document.addEventListener("focusin", trapFocusHandlers.focusin), elementToFocus.focus(), elementToFocus.tagName === "INPUT" && ["search", "text", "email", "url"].includes(elementToFocus.type) && elementToFocus.value && elementToFocus.setSelectionRange(0, elementToFocus.value.length)
}
try {
  document.querySelector(":focus-visible")
} catch {
  focusVisiblePolyfill()
}

function focusVisiblePolyfill() {
  const navKeys = ["ARROWUP", "ARROWDOWN", "ARROWLEFT", "ARROWRIGHT", "TAB", "ENTER", "SPACE", "ESCAPE", "HOME", "END", "PAGEUP", "PAGEDOWN"];
  let currentFocusedElement = null,
    mouseClick = null;
  window.addEventListener("keydown", event => {
    navKeys.includes(event.code.toUpperCase()) && (mouseClick = !1)
  }), window.addEventListener("mousedown", event => {
    mouseClick = !0
  }), window.addEventListener("focus", () => {
    currentFocusedElement && currentFocusedElement.classList.remove("focused"), !mouseClick && (currentFocusedElement = document.activeElement, currentFocusedElement.classList.add("focused"))
  }, !0)
}

function pauseAllMedia() {
  document.querySelectorAll(".js-youtube").forEach(video => {
    video.contentWindow.postMessage('{"event":"command","func":"pauseVideo","args":""}', "*")
  }), document.querySelectorAll(".js-vimeo").forEach(video => {
    video.contentWindow.postMessage('{"method":"pause"}', "*")
  }), document.querySelectorAll("video").forEach(video => video.pause()), document.querySelectorAll("product-model").forEach(model => {
    model.modelViewerUI && model.modelViewerUI.pause()
  })
}

function removeTrapFocus(elementToFocus = null) {
  document.removeEventListener("focusin", trapFocusHandlers.focusin), document.removeEventListener("focusout", trapFocusHandlers.focusout), document.removeEventListener("keydown", trapFocusHandlers.keydown), elementToFocus && elementToFocus.focus()
}

function onKeyUpEscape(event) {
  if (event.code.toUpperCase() !== "ESCAPE") return;
  const openDetailsElement = event.target.closest("details[open]");
  if (!openDetailsElement) return;
  const summaryElement = openDetailsElement.querySelector("summary");
  openDetailsElement.removeAttribute("open"), summaryElement.setAttribute("aria-expanded", !1), summaryElement.focus()
}
class QuantityInput extends HTMLElement {
  constructor() {
    super(), this.input = this.querySelector("input"), this.changeEvent = new Event("change", {
      bubbles: !0
    }), this.input.addEventListener("change", this.onInputChange.bind(this)), this.querySelectorAll("button").forEach(button => button.addEventListener("click", this.onButtonClick.bind(this)))
  }
  quantityUpdateUnsubscriber = void 0;
  connectedCallback() {
    this.validateQtyRules(), this.quantityUpdateUnsubscriber = subscribe(PUB_SUB_EVENTS.quantityUpdate, this.validateQtyRules.bind(this))
  }
  disconnectedCallback() {
    this.quantityUpdateUnsubscriber && this.quantityUpdateUnsubscriber()
  }
  onInputChange(event) {
    this.validateQtyRules()
  }
  onButtonClick(event) {
    event.preventDefault();
    const previousValue = this.input.value;
    event.target.name === "plus" ? parseInt(this.input.dataset.min) > parseInt(this.input.step) && this.input.value == 0 ? this.input.value = this.input.dataset.min : this.input.stepUp() : this.input.stepDown(), previousValue !== this.input.value && this.input.dispatchEvent(this.changeEvent), this.input.dataset.min === previousValue && event.target.name === "minus" && (this.input.value = parseInt(this.input.min))
  }
  validateQtyRules() {
    const value = parseInt(this.input.value);
    if (this.input.min && this.querySelector(".quantity__button[name='minus']").classList.toggle("disabled", parseInt(value) <= parseInt(this.input.min)), this.input.max) {
      const max = parseInt(this.input.max);
      this.querySelector(".quantity__button[name='plus']").classList.toggle("disabled", value >= max)
    }
  }
}
customElements.define("quantity-input", QuantityInput);

function debounce(fn, wait) {
  let t;
  return (...args) => {
    clearTimeout(t), t = setTimeout(() => fn.apply(this, args), wait)
  }
}

function throttle(fn, delay) {
  let lastCall = 0;
  return function(...args) {
    const now = new Date().getTime();
    if (!(now - lastCall < delay)) return lastCall = now, fn(...args)
  }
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

function showDiscountNotification(message) {
  const existing = document.querySelector("#banner-discount-notification");
  existing && existing.remove();
  const text = message || "Savings Applied to Cart! \u{1F389}",
    discountCodeAlert = document.createElement("div");
  discountCodeAlert.id = "banner-discount-notification";
  const messageText = document.createElement("span");
  messageText.textContent = text, discountCodeAlert.appendChild(messageText), discountCodeAlert.style.cssText = `
    position: fixed;
    bottom: -100px;
    left: 50%;
    transform: translateX(-50%);
    background: white;
    color: black;
    padding: 14px 24px;
    border-radius: 999px;
    font-size: 16px;
    font-weight: 600;
    box-shadow: 0 4px 12px rgba(0,0,0,0.2);
    z-index: 9999;
    text-align: center;
    width: fit-content;
    min-width: 260px;
    transition: bottom 0.5s ease, opacity 0.5s ease;
  `, document.body.appendChild(discountCodeAlert);
  const isDesktop = window.matchMedia("(min-width: 768px)").matches;
  setTimeout(() => discountCodeAlert.style.bottom = isDesktop ? "100px" : "30px", 100), setTimeout(() => {
    discountCodeAlert.style.opacity = "0", setTimeout(() => discountCodeAlert.remove(), 1e3)
  }, 2500)
}
typeof window.Shopify > "u" && (window.Shopify = {}), Shopify.bind = function(fn, scope) {
  return function() {
    return fn.apply(scope, arguments)
  }
}, Shopify.setSelectorByValue = function(selector, value) {
  for (var i = 0, count = selector.options.length; i < count; i++) {
    var option = selector.options[i];
    if (value == option.value || value == option.innerHTML) return selector.selectedIndex = i, i
  }
}, Shopify.addListener = function(target, eventName, callback) {
  target.addEventListener ? target.addEventListener(eventName, callback, !1) : target.attachEvent("on" + eventName, callback)
}, Shopify.postLink = function(path, options) {
  options = options || {};
  var method = options.method || "post",
    params = options.parameters || {},
    form = document.createElement("form");
  form.setAttribute("method", method), form.setAttribute("action", path);
  for (var key in params) {
    var hiddenField = document.createElement("input");
    hiddenField.setAttribute("type", "hidden"), hiddenField.setAttribute("name", key), hiddenField.setAttribute("value", params[key]), form.appendChild(hiddenField)
  }
  document.body.appendChild(form), form.submit(), document.body.removeChild(form)
}, Shopify.CountryProvinceSelector = function(country_domid, province_domid, options) {
  this.countryEl = document.getElementById(country_domid), this.provinceEl = document.getElementById(province_domid), this.provinceContainer = document.getElementById(options.hideElement || province_domid), Shopify.addListener(this.countryEl, "change", Shopify.bind(this.countryHandler, this)), this.initCountry(), this.initProvince()
}, Shopify.CountryProvinceSelector.prototype = {
  initCountry: function() {
    var value = this.countryEl.getAttribute("data-default");
    Shopify.setSelectorByValue(this.countryEl, value), this.countryHandler()
  },
  initProvince: function() {
    var value = this.provinceEl.getAttribute("data-default");
    value && this.provinceEl.options.length > 0 && Shopify.setSelectorByValue(this.provinceEl, value)
  },
  countryHandler: function(e) {
    var opt = this.countryEl.options[this.countryEl.selectedIndex],
      raw = opt.getAttribute("data-provinces"),
      provinces = JSON.parse(raw);
    if (this.clearOptions(this.provinceEl), provinces && provinces.length == 0) this.provinceContainer.style.display = "none";
    else {
      for (var i = 0; i < provinces.length; i++) {
        var opt = document.createElement("option");
        opt.value = provinces[i][0], opt.innerHTML = provinces[i][1], this.provinceEl.appendChild(opt)
      }
      this.provinceContainer.style.display = ""
    }
  },
  clearOptions: function(selector) {
    for (; selector.firstChild;) selector.removeChild(selector.firstChild)
  },
  setOptions: function(selector, values) {
    for (var i = 0, count = values.length; i < values.length; i++) {
      var opt = document.createElement("option");
      opt.value = values[i], opt.innerHTML = values[i], selector.appendChild(opt)
    }
  }
};
class MenuDrawer extends HTMLElement {
  constructor() {
    super(), this.mainDetailsToggle = this.querySelector("details"), this.addEventListener("keyup", this.onKeyUp.bind(this)), this.addEventListener("focusout", this.onFocusOut.bind(this)), this.bindEvents()
  }
  bindEvents() {
    this.querySelectorAll("summary").forEach(summary => summary.addEventListener("click", this.onSummaryClick.bind(this))), this.querySelectorAll("button:not(.localization-selector):not(.country-selector__close-button):not(.country-filter__reset-button)").forEach(button => button.addEventListener("click", this.onCloseButtonClick.bind(this)))
  }
  onKeyUp(event) {
    if (event.code.toUpperCase() !== "ESCAPE") return;
    const openDetailsElement = event.target.closest("details[open]");
    openDetailsElement && (openDetailsElement === this.mainDetailsToggle ? this.closeMenuDrawer(event, this.mainDetailsToggle.querySelector("summary")) : this.closeSubmenu(openDetailsElement))
  }
  onSummaryClick(event) {
    const summaryElement = event.currentTarget,
      detailsElement = summaryElement.parentNode,
      parentMenuElement = detailsElement.closest(".has-submenu"),
      isOpen = detailsElement.hasAttribute("open"),
      reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)");

    function addTrapFocus() {
      trapFocus(summaryElement.nextElementSibling, detailsElement.querySelector("button")), summaryElement.nextElementSibling.removeEventListener("transitionend", addTrapFocus)
    }
    detailsElement === this.mainDetailsToggle ? (isOpen && event.preventDefault(), isOpen ? this.closeMenuDrawer(event, summaryElement) : this.openMenuDrawer(summaryElement), window.matchMedia("(max-width: 990px)") && document.documentElement.style.setProperty("--viewport-height", `${window.innerHeight}px`)) : setTimeout(() => {
      detailsElement.classList.add("menu-opening"), summaryElement.setAttribute("aria-expanded", !0), parentMenuElement && parentMenuElement.classList.add("submenu-open"), !reducedMotion || reducedMotion.matches ? addTrapFocus() : summaryElement.nextElementSibling.addEventListener("transitionend", addTrapFocus)
    }, 100)
  }
  openMenuDrawer(summaryElement) {
    setTimeout(() => {
      this.mainDetailsToggle.classList.add("menu-opening")
    }), summaryElement.setAttribute("aria-expanded", !0), trapFocus(this.mainDetailsToggle, summaryElement), document.body.classList.add(`overflow-hidden-${this.dataset.breakpoint}`), this.closest(".shopify-section").classList.add("menu-drawer-opened")
  }
  closeMenuDrawer(event, elementToFocus = !1) {
    event !== void 0 && (this.mainDetailsToggle.classList.remove("menu-opening"), this.mainDetailsToggle.querySelectorAll("details").forEach(details => {
      details.removeAttribute("open"), details.classList.remove("menu-opening")
    }), this.mainDetailsToggle.querySelectorAll(".submenu-open").forEach(submenu => {
      submenu.classList.remove("submenu-open")
    }), document.body.classList.remove(`overflow-hidden-${this.dataset.breakpoint}`), this.closest(".shopify-section").classList.remove("menu-drawer-opened"), removeTrapFocus(elementToFocus), this.closeAnimation(this.mainDetailsToggle), event instanceof KeyboardEvent && elementToFocus?.setAttribute("aria-expanded", !1))
  }
  onFocusOut() {
    setTimeout(() => {
      this.mainDetailsToggle.hasAttribute("open") && !this.mainDetailsToggle.contains(document.activeElement) && this.closeMenuDrawer()
    })
  }
  onCloseButtonClick(event) {
    const detailsElement = event.currentTarget.closest("details");
    this.closeSubmenu(detailsElement)
  }
  closeSubmenu(detailsElement) {
    const parentMenuElement = detailsElement.closest(".submenu-open");
    parentMenuElement && parentMenuElement.classList.remove("submenu-open"), detailsElement.classList.remove("menu-opening"), detailsElement.querySelector("summary").setAttribute("aria-expanded", !1), removeTrapFocus(detailsElement.querySelector("summary")), this.closeAnimation(detailsElement)
  }
  closeAnimation(detailsElement) {
    let animationStart;
    const handleAnimation = time => {
      animationStart === void 0 && (animationStart = time), time - animationStart < 400 ? window.requestAnimationFrame(handleAnimation) : (detailsElement.removeAttribute("open"), detailsElement.closest("details[open]") && trapFocus(detailsElement.closest("details[open]"), detailsElement.querySelector("summary")))
    };
    window.requestAnimationFrame(handleAnimation)
  }
}
customElements.define("menu-drawer", MenuDrawer);
class HeaderDrawer extends MenuDrawer {
  constructor() {
    super()
  }
  openMenuDrawer(summaryElement) {
    this.header = this.header || document.querySelector(".section-header"), this.borderOffset = this.borderOffset || this.closest(".header-wrapper").classList.contains("header-wrapper--border-bottom") ? 1 : 0, document.documentElement.style.setProperty("--header-bottom-position", `${parseInt(this.header.getBoundingClientRect().bottom-this.borderOffset)}px`), this.header.classList.add("menu-open"), setTimeout(() => {
      this.mainDetailsToggle.classList.add("menu-opening")
    }), summaryElement.setAttribute("aria-expanded", !0), window.addEventListener("resize", this.onResize), trapFocus(this.mainDetailsToggle, summaryElement), document.body.classList.add(`overflow-hidden-${this.dataset.breakpoint}`)
  }
  closeMenuDrawer(event, elementToFocus) {
    elementToFocus && (super.closeMenuDrawer(event, elementToFocus), this.header.classList.remove("menu-open"), window.removeEventListener("resize", this.onResize))
  }
  onResize = () => {
    this.header && document.documentElement.style.setProperty("--header-bottom-position", `${parseInt(this.header.getBoundingClientRect().bottom-this.borderOffset)}px`), document.documentElement.style.setProperty("--viewport-height", `${window.innerHeight}px`)
  }
}
customElements.define("header-drawer", HeaderDrawer);
class ModalDialog extends HTMLElement {
  constructor() {
    super(), this.querySelector('[id^="ModalClose-"]').addEventListener("click", this.hide.bind(this, !1)), this.addEventListener("keyup", event => {
      event.code.toUpperCase() === "ESCAPE" && this.hide()
    }), this.classList.contains("media-modal") ? this.addEventListener("pointerup", event => {
      event.pointerType === "mouse" && !event.target.closest("deferred-media, product-model") && this.hide()
    }) : this.addEventListener("click", event => {
      event.target === this && this.hide()
    })
  }
  connectedCallback() {
    this.moved || (this.moved = !0, this.dataset.section = this.closest(".shopify-section").id.replace("shopify-section-", ""), document.body.appendChild(this))
  }
  show(opener) {
    this.openedBy = opener;
    const popup = this.querySelector(".template-popup");
    document.body.classList.add("overflow-hidden"), this.setAttribute("open", ""), popup && popup.loadContent(), trapFocus(this, this.querySelector('[role="dialog"]')), window.pauseAllMedia()
  }
  hide() {
    document.body.classList.remove("overflow-hidden"), document.body.dispatchEvent(new CustomEvent("modalClosed")), this.removeAttribute("open"), removeTrapFocus(this.openedBy), window.pauseAllMedia()
  }
}
customElements.define("modal-dialog", ModalDialog);
class TooltipElement extends HTMLElement {
  constructor() {
    super(), window.matchMedia("(max-width: 980px)").matches && (this.addEventListener("click", event => {
      event.stopPropagation(), this.toggleTooltip()
    }), document.addEventListener("click", () => {
      this.closeTooltip()
    })), this.addEventListener("keydown", event => {
      if (event.key === "Enter" || event.key === " ") {
        if (!event.target.closest('[role="button"]')) return;
        event.preventDefault(), event.stopPropagation(), this.toggleTooltip()
      } else event.key === "Escape" && this.closeTooltip()
    })
  }
  toggleTooltip() {
    this.querySelector(".tooltip__content").classList.toggle("tooltip__content--active")
  }
  closeTooltip() {
    this.querySelector(".tooltip__content").classList.remove("tooltip__content--active")
  }
}
if (customElements.define("block-tooltip", TooltipElement), !customElements.get("slider-component")) {
  class SliderComponent extends HTMLElement {
    constructor() {
      super()
    }
    connectedCallback() {
      if (this.slider = this.querySelector('[id^="Slider-"]'), this.sliderItems = this.querySelectorAll('[id^="Slide-"]'), this.enableSliderLooping = !1, this.currentPageElement = this.querySelector(".slider-counter--current"), this.prevButton = this.querySelector('button[name="previous"]'), this.nextButton = this.querySelector('button[name="next"]'), this.sliderItemsToShow = [], this.sliderItemOffset = 0, this.slidesPerPage = 0, this.totalPages = 0, this.currentPage = 0, !this.slider || !this.nextButton) return;
      this.initPages(), new ResizeObserver(_entries => this.initPages()).observe(this.slider), this.slider.addEventListener("scroll", this.update.bind(this)), this.prevButton.addEventListener("click", this.onButtonClick.bind(this)), this.nextButton.addEventListener("click", this.onButtonClick.bind(this))
    }
    initPages() {
      this.sliderItemsToShow = Array.from(this.sliderItems).filter(element => element.clientWidth > 0), !(this.sliderItemsToShow.length < 2) && (this.sliderItemOffset = this.sliderItemsToShow[1].offsetLeft - this.sliderItemsToShow[0].offsetLeft, this.slidesPerPage = Math.floor((this.slider.clientWidth - this.sliderItemsToShow[0].offsetLeft) / this.sliderItemOffset), this.totalPages = this.sliderItemsToShow.length - this.slidesPerPage + 1, this.update())
    }
    resetPages() {
      this.sliderItems = this.querySelectorAll('[id^="Slide-"]'), this.initPages()
    }
    update() {
      const previousPage = this.currentPage;
      this.currentPage = Math.round(this.slider.scrollLeft / this.sliderItemOffset) + 1, this.currentPage !== previousPage && this.dispatchEvent(new CustomEvent("slideChanged", {
        detail: {
          currentPage: this.currentPage,
          currentElement: this.sliderItemsToShow[this.currentPage - 1]
        }
      })), !this.enableSliderLooping && (this.isSlideVisible(this.sliderItemsToShow[0]) && this.slider.scrollLeft === 0 ? this.prevButton.setAttribute("disabled", "disabled") : this.prevButton.removeAttribute("disabled"), Math.abs(this.slider.scrollLeft + this.slider.clientWidth - this.slider.scrollWidth) <= 1 ? this.nextButton.setAttribute("disabled", "disabled") : this.nextButton.removeAttribute("disabled"))
    }
    isSlideVisible(element, offset = 0) {
      const lastVisibleSlide = this.slider.clientWidth + this.slider.scrollLeft - offset;
      return element.offsetLeft + element.clientWidth <= lastVisibleSlide + 1 && element.offsetLeft >= this.slider.scrollLeft
    }
    onButtonClick(event) {
      event.preventDefault();
      const step = event.currentTarget.dataset.step || 1,
        slideScrollPosition = event.currentTarget.name === "next" ? this.slider.scrollLeft + step * this.sliderItemOffset : this.slider.scrollLeft - step * this.sliderItemOffset;
      this.slider.scrollTo({
        left: slideScrollPosition
      })
    }
  }
  customElements.define("slider-component", SliderComponent)
}
class BulkModal extends HTMLElement {
  constructor() {
    super()
  }
  connectedCallback() {
    const handleIntersection = (entries, observer) => {
      if (entries[0].isIntersecting && (observer.unobserve(this), this.innerHTML.trim() === "")) {
        const productUrl = this.dataset.url.split("?")[0];
        fetch(`${productUrl}?section_id=bulk-quick-order-list`).then(response => response.text()).then(responseText => {
          const sourceQty = new DOMParser().parseFromString(responseText, "text/html").querySelector(".quick-order-list-container").parentNode;
          this.innerHTML = sourceQty.innerHTML
        }).catch(e => {
          console.error(e)
        })
      }
    };
    new IntersectionObserver(handleIntersection.bind(this)).observe(document.querySelector(`#QuickBulk-${this.dataset.productId}-${this.dataset.sectionId}`))
  }
}
customElements.define("bulk-modal", BulkModal);
class ModalOpener extends HTMLElement {
  constructor() {
    super();
    const button = this.querySelector("button");
    button && button.addEventListener("click", () => {
      const modal = document.querySelector(this.getAttribute("data-modal"));
      modal && modal.show(button)
    })
  }
}
customElements.define("modal-opener", ModalOpener);
class DeferredMedia extends HTMLElement {
  constructor() {
    super();
    const poster = this.querySelector('[id^="Deferred-Poster-"]');
    poster && poster.addEventListener("click", this.loadContent.bind(this))
  }
  loadContent(focus = !0) {
    if (window.pauseAllMedia(), !this.getAttribute("loaded")) {
      const content = document.createElement("div");
      content.appendChild(this.querySelector("template").content.firstElementChild.cloneNode(!0)), this.setAttribute("loaded", !0);
      const deferredElement = this.appendChild(content.querySelector("video, model-viewer, iframe"));
      focus && deferredElement.focus(), deferredElement.nodeName == "VIDEO" && deferredElement.getAttribute("autoplay") && deferredElement.play();
      const formerStyle = deferredElement.getAttribute("style");
      deferredElement.setAttribute("style", "display: block;"), window.setTimeout(() => {
        deferredElement.setAttribute("style", formerStyle)
      }, 0)
    }
  }
}
customElements.define("deferred-media", DeferredMedia);
const ClearanceTierPricing = (function() {
  let cachedCount = null,
    inFlight = null;
  const subscribers = new Set;

  function getDiscountPercentage(count, flags) {
    const {
      hasSelectTag = !1, hasBaseTag = !1, isClearance = !0
    } = flags || {};
    return resolveClearanceDiscount({
      hasSelectTag,
      hasBaseTag,
      isClearance,
      count
    })
  }

  function countClearanceItems(cart) {
    return Array.isArray(cart?.items) ? cart.items.reduce(function(total, item) {
      return item.properties?._clearance === "true" ? total + item.quantity : total
    }, 0) : 0
  }
  async function fetchCount() {
    try {
      const cart = await (await fetch(`${window.Shopify.routes.root}cart.js`)).json();
      cachedCount = countClearanceItems(cart)
    } catch {
      cachedCount = cachedCount || 0
    }
    return cachedCount
  }

  function getCount() {
    return cachedCount !== null ? Promise.resolve(cachedCount) : (inFlight || (inFlight = fetchCount().finally(() => inFlight = null)), inFlight)
  }

  function notify(count) {
    subscribers.forEach(fn => fn(count))
  }
  async function refresh() {
    cachedCount = null, notify(await getCount())
  }

  function subscribe2(fn) {
    return isClearanceTagMode() ? (fn(0), () => {}) : (subscribers.add(fn), getCount().then(fn), () => subscribers.delete(fn))
  }
  return document.addEventListener("cartaddsuccess", refresh), document.addEventListener("cartupdatesuccess", refresh), document.addEventListener("cartremovesuccess", refresh), document.addEventListener("clearanceatcsuccess", refresh), {
    subscribe: subscribe2,
    getDiscountPercentage
  }
})();
if (!customElements.get("rebuilt-product-card")) {
  class RebuiltProductCard extends HTMLElement {
    abortController = null;
    isEffectActive = !1;
    constructor() {
      super()
    }
    connectedCallback() {
      this.moneyPrefix = this.dataset.moneyPrefix || "", this.init(), this.openQuickAddModal(), this.addEventListener("change", this.onChangeSwatch.bind(this)), this.subscribeToClearancePricing(), this.dataset.shouldRedirect === "true" ? this.clickAnchor() : this.interceptAnchorClick()
    }
    disconnectedCallback() {
      this.removeEventListener("change", this.onChangeSwatch.bind(this)), this.unsubscribeClearancePricing?.()
    }
    getClearanceFlags() {
      return {
        hasSelectTag: this.dataset.clearanceSelectTagged === "true",
        hasBaseTag: this.dataset.clearanceBaseTagged === "true",
        isClearance: this.dataset.isClearance === "true"
      }
    }
    hasClearanceDiscount(count) {
      return ClearanceTierPricing.getDiscountPercentage(count, this.getClearanceFlags()) > 0
    }
    subscribeToClearancePricing() {
      this.hasClearanceDiscount(0) && (this.unsubscribeClearancePricing = ClearanceTierPricing.subscribe(count => {
        this.clearanceCount = count, this.applyClearanceTierPricing(count)
      }))
    }
    async onChangeSwatch(event) {
      const target = event.target,
        productUrl = target.value,
        productJson = await this.fetchProductAndUpdateGallery(productUrl);
      this.updateCardContent(target, productJson), this.updateWishlistButton(target, productJson)
    }
    checkForFavoriteButton() {}
    init() {
      if (this.dataset.disableSwiper === "true") return;
      const swiperElement = this.querySelector(".js-swiper"),
        swiperPagination = this.querySelector(".swiper-pagination");
      swiperElement && (this.swiper = new Swiper(swiperElement, {
        direction: "horizontal",
        slidesPerView: 1,
        loop: !1,
        pagination: {
          el: swiperPagination,
          type: "progressbar"
        }
      }), Number(this.dataset.index) === 0 && (this.observer = new IntersectionObserver(entries => {
        entries.forEach(entry => {
          entry.isIntersecting && (this.startSliderEffect(), this.observer.unobserve(this))
        })
      }, {
        threshold: 1
      }), this.observer.observe(this)))
    }
    async fetchProductAndUpdateGallery(url) {
      this.abortController?.abort(), this.abortController = new AbortController, this.querySelector(".js-loading-spinner").style.display = "block", this.querySelector(".rebuilt-product-card__inner-wrapper").classList.add("loading");
      try {
        const response = await fetch(url, {
          signal: this.abortController.signal
        });
        if (!response.ok) throw new Error(`Failed to fetch product page: HTTP error ${response.status}`);
        const responseJson = await response.json();
        let media = [...responseJson.media];
        if (this.dataset.useSecondImage === "true" && media.length >= 2) {
          const temp = media[0];
          media[0] = media[1], media[1] = temp
        }
        const tags = responseJson.tags,
          productUrl = `/products/${responseJson.handle}`;
        this.productLink.href = productUrl, this.carouselLink.href = productUrl;
        const clearanceTagNames = ["Clearance", window.TC_CLEARANCE_CONFIG?.baseTag, window.TC_CLEARANCE_CONFIG?.selectTag].filter(Boolean);
        this.dataset.isClearance = clearanceTagNames.some(tag => tags.includes(tag)), tags.includes("Final Sale") || tags.includes("finalsale") || tags.includes("final-sale") ? this.dataset.isFinalSale = !0 : this.dataset.isFinalSale = !1;
        const swiperWrapper = this.querySelector(".swiper-wrapper");
        if (swiperWrapper) {
          const slidesHtml = media.map(image => `
            <div class="swiper-slide">
              <img src="${image.src}&width=500" alt="${image.alt}" loading="lazy" width="258" height="328" />
            </div>
          `).join("");
          swiperWrapper.innerHTML = slidesHtml
        }
        return this.swiper && this.swiper.update(), responseJson
      } catch (error) {
        if (error.name === "AbortError") return;
        throw error
      } finally {
        this.abortController = null, this.querySelector(".rebuilt-product-card__inner-wrapper").classList.remove("loading"), this.querySelector(".js-loading-spinner").style.display = "none"
      }
    }
    updateCardContent(target, productJson) {
      const productPrice = Number(target.dataset.productPrice),
        productCompareAtPrice = Number(target.dataset.productCompareAtPrice),
        productFormattedPrice = target.dataset.productFormattedPrice,
        productFormattedCompareAtPrice = target.dataset.productFormattedCompareAtPrice,
        productSavingsPercentage = Number(target.dataset.productDiscount),
        productFormattedSavingsAmount = target.dataset.productFormattedSavingsAmount,
        discountText = target.dataset.discountText,
        isMostLiked = target.dataset.tagMostLiked === "true",
        isSecondMostLiked = target.dataset.tagSecondMostLiked === "true",
        isNewArrival = target.dataset.tagNewArrival === "true";
      this.productPrice.textContent = productFormattedPrice, this.productCompareAtPrice.textContent = productFormattedCompareAtPrice, this.updateCompareAtPriceVisibility(productCompareAtPrice, productPrice), this.discountPromoBadge.dataset.discountPercentage = productSavingsPercentage, Number(productSavingsPercentage) === 0 || !Number(productSavingsPercentage) || discountText === "0% OFF" || discountText === "% OFF" ? this.discountPromoBadge.closest(".rebuilt-product-card__discount-box-wrapper")?.classList.remove("active") : this.discountPromoBadge.closest(".rebuilt-product-card__discount-box-wrapper")?.classList.add("active"), this.discountPromoBadge.textContent = discountText;
      const mostLikedBadge = this.querySelector(".js-most-liked"),
        secondMostLikedBadge = this.querySelector(".js-second-most-liked"),
        newArrivalBadge = this.querySelector(".js-new-arrival");
      if (this.dataset.isClearance === "true") {
        const compareAtPriceEl = this.querySelector(".pc-clear-top__right-msrp--price"),
          savingsLabelEl = this.querySelector(".pc-clear-top__right-total-savings--label"),
          savingsAmtEl = this.querySelector(".pc-clear-top__right-total-savings--amt"),
          priceEl = this.querySelector(".pc-clear-top__right-deal--price");
        compareAtPriceEl !== null && (compareAtPriceEl.style.display = "none"), savingsLabelEl !== null && (savingsLabelEl.style.display = "none"), savingsAmtEl !== null && (savingsAmtEl.style.display = "none"), priceEl !== null && (priceEl.style.display = "none"), productCompareAtPrice > productPrice && (compareAtPriceEl !== null && (compareAtPriceEl.style.display = "block", compareAtPriceEl.textContent = productFormattedCompareAtPrice), savingsLabelEl !== null && (savingsLabelEl.style.display = "block", savingsLabelEl.innerHTML = `<span>total </span>savings (${productSavingsPercentage}%)`), savingsAmtEl !== null && (savingsAmtEl.style.display = "block", savingsAmtEl.textContent = productFormattedSavingsAmount), priceEl !== null && (priceEl.style.display = "block", priceEl.textContent = productFormattedPrice))
      }
      isMostLiked ? mostLikedBadge.style.display = "block" : mostLikedBadge.style.display = "none", isSecondMostLiked ? secondMostLikedBadge.style.display = "block" : secondMostLikedBadge.style.display = "none", isNewArrival ? newArrivalBadge.style.display = "block" : newArrivalBadge.style.display = "none";
      const title = productJson.title,
        productUrl = `/products/${productJson.handle}`,
        currency = target.dataset.currency;
      this.quickAddButton && (this.quickAddButton.dataset.productHref = productUrl, this.quickAddButton.ariaLabel = `Quick add modal ${title}`, this.quickAddButton.dataset.productId = productJson.id, this.quickAddButton.dataset.productTitle = title, this.quickAddButton.dataset.productVendor = productJson.vendor, this.quickAddButton.dataset.productType = productJson.type, this.quickAddButton.dataset.productFormattedPrice = productFormattedPrice, this.quickAddButton.dataset.currency = currency);
      const secondQuickAddButton = this.querySelector(".pc-clear-bottom__quick-add");
      if (secondQuickAddButton && (secondQuickAddButton.dataset.productHref = productUrl, secondQuickAddButton.ariaLabel = `Quick add modal ${title}`, secondQuickAddButton.dataset.productId = productJson.id, secondQuickAddButton.dataset.productTitle = title, secondQuickAddButton.dataset.productVendor = productJson.vendor, secondQuickAddButton.dataset.productType = productJson.type, secondQuickAddButton.dataset.productFormattedPrice = productFormattedPrice, secondQuickAddButton.dataset.currency = currency), this.dataset.productPrice = (productPrice / 100).toFixed(2), this.dataset.productTitle = title, this.dataset.packSize = target.dataset.packSize, this.dataset.productId = productJson.id, this.dataset.packSizeNumber === "0" && this.dataset.isClearance === "true") {
        const singleColor = target.dataset.productColor;
        this.productSingleColor && singleColor && (this.productSingleColor.textContent = singleColor)
      } else this.productTitle && (this.productTitle.textContent = target.dataset.productTitle);
      if (this.productColors && (this.productColors.textContent = target.dataset.productColor || ""), target.dataset.clearanceSelectTagged && (this.dataset.clearanceSelectTagged = target.dataset.clearanceSelectTagged), target.dataset.clearanceBaseTagged && (this.dataset.clearanceBaseTagged = target.dataset.clearanceBaseTagged), this.hasClearanceDiscount(this.clearanceCount ?? 0)) {
        const baseCents = Number(target.dataset.clearanceBasePrice) || Math.max(productCompareAtPrice || 0, productPrice || 0);
        this.dataset.clearanceBasePrice = String(baseCents);
        const priceCents = Number(target.dataset.clearancePrice) || productPrice || 0;
        priceCents > 0 && (this.dataset.clearancePrice = String(priceCents)), this.applyClearanceTierPricing(this.clearanceCount ?? 0)
      }
    }
    updateCompareAtPriceVisibility(productCompareAtPrice, productPrice) {
      const compareAtPriceWrapper = this.productCompareAtPrice?.closest(".rebuilt-product-card__price");
      if (!compareAtPriceWrapper) return;
      const shouldHideCompareAtPrice = !productCompareAtPrice || productCompareAtPrice <= productPrice;
      compareAtPriceWrapper.style.display = shouldHideCompareAtPrice ? "none" : ""
    }
    formatCardMoney(cents) {
      const formatted = window.Shopify?.formatMoney ? window.Shopify.formatMoney(cents) : `$${(Number(cents)/100).toFixed(2)}`;
      return this.moneyPrefix + formatted
    }
    applyClearanceTierPricing(count) {
      const discountPercentage = ClearanceTierPricing.getDiscountPercentage(count, this.getClearanceFlags());
      if (!(discountPercentage > 0)) return;
      const baseCents = Number(this.dataset.clearanceBasePrice);
      if (!Number.isFinite(baseCents) || baseCents <= 0) return;
      const priceCents = Number(this.dataset.clearancePrice) || baseCents,
        discountAmount = Math.floor(priceCents * discountPercentage / 100),
        finalCents = priceCents - discountAmount;
      this.productPrice && (this.productPrice.textContent = this.formatCardMoney(finalCents));
      const totalDiscount = baseCents > finalCents ? Math.round((baseCents - finalCents) / baseCents * 100) : discountPercentage;
      this.updateClearanceCompareAtPrice(baseCents, finalCents), this.updateClearanceDiscountBadge(totalDiscount), this.updateClearancePerItemPrice(finalCents)
    }
    updateClearanceCompareAtPrice(baseCents, finalCents) {
      const compareAtEl = this.productCompareAtPrice;
      if (!compareAtEl) return;
      const wrapper = compareAtEl.closest(".rebuilt-product-card__price");
      if (!(baseCents > finalCents)) {
        wrapper && (wrapper.style.display = "none");
        return
      }
      compareAtEl.textContent = this.formatCardMoney(baseCents), wrapper && (wrapper.style.display = "")
    }
    updateClearanceDiscountBadge(discountPercentage) {
      const badge = this.discountPromoBadge;
      if (!badge) return;
      const template = this.dataset.percentOffTemplate;
      template && (badge.textContent = template.replace("%PCT%", discountPercentage)), badge.dataset.discountPercentage = discountPercentage, badge.closest(".rebuilt-product-card__discount-box-wrapper")?.classList.add("active")
    }
    updateClearancePerItemPrice(finalCents) {
      const perItemEl = this.querySelector(".js-product-per-item-price"),
        packSizeNumber = Number(this.dataset.packSizeNumber);
      if (!perItemEl || !(packSizeNumber > 1)) return;
      const template = perItemEl.dataset.perItemTemplate;
      if (!template) return;
      const perItemCents = Math.round(finalCents / packSizeNumber);
      perItemEl.textContent = template.replace("%PRICE%", this.formatCardMoney(perItemCents))
    }
    startSliderEffect() {
      this.isEffectActive || (this.isEffectActive = !0, this.swiper.slideTo(1, 400), this.swiper.setTranslate(-100), this.swiper.on("transitionEnd", () => {
        this.isEffectActive && (this.swiper.slideTo(0, 150), this.isEffectActive = !1)
      }))
    }
    openQuickAddModal() {
      this.addEventListener("click", event => {
        event.target.closest("a.badge__link") && (event.preventDefault(), this.quickAddButton.click())
      })
    }
    interceptAnchorClick() {
      this.addEventListener("click", event => {
        const anchor = event.target.closest("a:not(.badge__link)");
        if (anchor) {
          if (anchor.dataset.type === "gift-card") return;
          event.preventDefault(), this.quickAddButton.click()
        }
      })
    }
    clickAnchor() {
      this.addEventListener("click", event => {
        if (event.target.closest("a:not(.badge__link)")) {
          const dataObject = {
            event: "select_item",
            membership_status: this.dataset.membershipStatus,
            ...window.intelligemsMeta,
            userId: this.dataset.customerId || null,
            login_status: this.dataset.loginStatus,
            page_type: this.dataset.pdpType,
            ecommerce: {
              item_list_id: this.dataset.collectionId,
              item_list_name: this.dataset.collectionTitle,
              currency: this.dataset.ecommerceCurrency,
              items: [{
                item_id: this.dataset.productId,
                item_name: this.dataset.productTitle,
                coupon: "",
                discount: this.dataset.productDiscount,
                index: Number(this.dataset.index) + 1,
                item_brand: this.dataset.productBrand,
                item_category: this.dataset.productCategory1,
                item_category2: this.dataset.productCategory2,
                item_category3: this.dataset.productCategory3,
                item_category4: "",
                item_category5: this.dataset.productCategory5,
                item_list_id: this.dataset.collectionId,
                item_list_name: this.dataset.collectionTitle,
                item_variant: this.dataset.colorPack,
                price: this.dataset.productPrice,
                quantity: 1
              }]
            }
          };
          window.dataLayer = window.dataLayer || [], dataLayer.push({
            ecommerce: null
          }), dataLayer.push(dataObject)
        }
      })
    }
    async updateWishlistButton(target, productJson) {
      const rivoFavoriteButton = this.querySelector("rivo-favorite-button");
      rivoFavoriteButton && (rivoFavoriteButton.dataset.productId = productJson.id, rivoFavoriteButton.dataset.variantId = "", rivoFavoriteButton.classList.remove("rivo-favorite-active"), typeof RivoProfileAlpine < "u" && typeof RivoProfileAlpine.store("rivo_favorite_products") < "u" && RivoProfileAlpine.store("rivo_favorite_products").find(item => item.product_id === productJson.id.toString()) && rivoFavoriteButton.classList.add("rivo-favorite-active"))
    }
    get wishlistButton() {
      return this.querySelector("rivo-favorite-button")
    }
    get productTitle() {
      return this.querySelector(".js-product-title")
    }
    get productSingleTitle() {
      return this.querySelector(".js-product-single-title")
    }
    get productSingleColor() {
      return this.querySelector(".js-product-single-color")
    }
    get productColors() {
      return this.querySelector(".js-product-colors")
    }
    get productLink() {
      return this.querySelector(".js-product-link")
    }
    get carouselLink() {
      return this.querySelector(".js-carousel-link")
    }
    get productPrice() {
      return this.querySelector(".js-product-price")
    }
    get productCompareAtPrice() {
      return this.querySelector(".js-product-compare-at-price")
    }
    get productTotalSavingsLabel() {
      return this.querySelector(".js-product-total-savings-label")
    }
    get productTotalSavingsAmt() {
      return this.querySelector(".js-product-total-savings-amt")
    }
    get quickAddButton() {
      return this.querySelector("quick-add-button")
    }
    get discountPromoBadge() {
      return this.querySelector(".js-price-with-active-promo")
    }
  }
  customElements.define("rebuilt-product-card", RebuiltProductCard)
}
class AccountIcon extends HTMLElement {
  constructor() {
    super(), this.icon = this.querySelector(".icon")
  }
  connectedCallback() {
    document.addEventListener("storefront:signincompleted", this.handleStorefrontSignInCompleted.bind(this))
  }
  handleStorefrontSignInCompleted(event) {
    event?.detail?.avatar && this.icon?.replaceWith(event.detail.avatar.cloneNode())
  }
}
customElements.define("account-icon", AccountIcon);
class BulkAdd extends HTMLElement {
  static ASYNC_REQUEST_DELAY = 250;
  constructor() {
    super(), this.queue = [], this.setRequestStarted(!1), this.ids = []
  }
  startQueue(id, quantity) {
    this.queue.push({
      id,
      quantity
    });
    const interval = setInterval(() => {
      this.queue.length > 0 ? this.requestStarted || this.sendRequest(this.queue) : clearInterval(interval)
    }, BulkAdd.ASYNC_REQUEST_DELAY)
  }
  sendRequest(queue) {
    this.setRequestStarted(!0);
    const items = {};
    queue.forEach(queueItem => {
      items[parseInt(queueItem.id)] = queueItem.quantity
    }), this.queue = this.queue.filter(queueElement => !queue.includes(queueElement)), this.updateMultipleQty(items)
  }
  setRequestStarted(requestStarted) {
    this._requestStarted = requestStarted
  }
  get requestStarted() {
    return this._requestStarted
  }
  resetQuantityInput(id) {
    const input = this.querySelector(`#Quantity-${id}`);
    input.value = input.getAttribute("value"), this.isEnterPressed = !1
  }
  setValidity(event, index, message) {
    event.target.setCustomValidity(message), event.target.reportValidity(), this.resetQuantityInput(index), event.target.select()
  }
  validateQuantity(event) {
    const inputValue = parseInt(event.target.value),
      index = event.target.dataset.index;
    inputValue < event.target.dataset.min ? this.setValidity(event, index, window.quickOrderListStrings.min_error.replace("[min]", event.target.dataset.min)) : inputValue > parseInt(event.target.max) ? this.setValidity(event, index, window.quickOrderListStrings.max_error.replace("[max]", event.target.max)) : inputValue % parseInt(event.target.step) != 0 ? this.setValidity(event, index, window.quickOrderListStrings.step_error.replace("[step]", event.target.step)) : (event.target.setCustomValidity(""), event.target.reportValidity(), event.target.setAttribute("value", inputValue), this.startQueue(index, inputValue))
  }
  getSectionInnerHTML(html, selector) {
    return new DOMParser().parseFromString(html, "text/html").querySelector(selector).innerHTML
  }
}
customElements.get("bulk-add") || customElements.define("bulk-add", BulkAdd);
class CartPerformance {
  static #metric_prefix = "cart-performance";
  static createStartingMarker(benchmarkName) {
    const metricName = `${CartPerformance.#metric_prefix}:${benchmarkName}`;
    return performance.mark(`${metricName}:start`)
  }
  static measureFromEvent(benchmarkName, event) {
    const metricName = `${CartPerformance.#metric_prefix}:${benchmarkName}`,
      startMarker = performance.mark(`${metricName}:start`, {
        startTime: event.timeStamp
      }),
      endMarker = performance.mark(`${metricName}:end`);
    performance.measure(benchmarkName, `${metricName}:start`, `${metricName}:end`)
  }
  static measureFromMarker(benchmarkName, startMarker) {
    const metricName = `${CartPerformance.#metric_prefix}:${benchmarkName}`,
      endMarker = performance.mark(`${metricName}:end`);
    performance.measure(benchmarkName, startMarker.name, `${metricName}:end`)
  }
  static measure(benchmarkName, callback) {
    const metricName = `${CartPerformance.#metric_prefix}:${benchmarkName}`,
      startMarker = performance.mark(`${metricName}:start`);
    callback();
    const endMarker = performance.mark(`${metricName}:end`);
    performance.measure(benchmarkName, `${metricName}:start`, `${metricName}:end`)
  }
}
async function openQuickAddModal(handle, dataAttributes = [], variantId = null) {
  const modal = document.querySelector("quick-modal");
  modal && (delete modal.dataset.liveStream, dataAttributes.length > 0 && dataAttributes.forEach(attribute => {
    modal.setAttribute(`data-${attribute.key}`, attribute.value)
  }), modal.dataset.productHref = window.Shopify?.routes?.root + "products/" + handle, await modal.open(!1, variantId))
}

function handleDepBoysAnnouncementLinks() {
  document.querySelectorAll(".new-announcement-bar__link").forEach(link => {
    link.removeEventListener("click", link.depBoysHandler), link.depBoysHandler = function(e) {
      const href = this.getAttribute("href");
      href && href.includes("open_menu=boys") && (e.preventDefault(), openMobileMenuForBoys())
    }, link.addEventListener("click", link.depBoysHandler)
  })
}

function openMobileMenuForBoys() {
  if (!document.querySelector(".section-mobile-nav")) {
    console.warn("Mobile nav section not found");
    return
  }
  const mobileNavToggle = document.getElementById("primary-nav-toggle");
  mobileNavToggle ? (mobileNavToggle.click(), console.log("mobileNavToggle clicked")) : console.warn("Mobile nav toggle button not found");
  let attempts = 0;
  const maxAttempts = 50,
    waitForMobileNav = () => {
      if (attempts++, attempts > maxAttempts) {
        console.warn("Timeout waiting for mobile nav to open");
        return
      }
      const mobileNavSection2 = document.querySelector(".section-mobile-nav");
      if (mobileNavSection2 && mobileNavSection2.classList.contains("active")) {
        const boysRadio = document.querySelector('input[value="mobile-nav-boys"]');
        boysRadio ? boysRadio.parentElement.click() : console.warn("Boys radio button not found")
      } else setTimeout(waitForMobileNav, 100)
    };
  setTimeout(waitForMobileNav, 100)
}
document.addEventListener("DOMContentLoaded", handleDepBoysAnnouncementLinks);
const boysAnnouncementBarObserver = new MutationObserver(mutations => {
  mutations.forEach(mutation => {
    mutation.type === "childList" && mutation.addedNodes.length > 0 && Array.from(mutation.addedNodes).some(node => node.nodeType === Node.ELEMENT_NODE ? node.querySelector(".new-announcement-bar__link") || node.classList.contains("new-announcement-bar__link") : !1) && setTimeout(handleDepBoysAnnouncementLinks, 100)
  })
});
class RecentlyViewed {
  static #STORAGE_KEY = "viewedProducts";
  static #MAX_PRODUCTS = 10;
  static addProduct(productId, pdpAppDataTitle = !1) {
    let viewedProducts = this.getProducts(),
      indexToRemove = -1;
    viewedProducts.forEach((product, index) => {
      product.pdpAppDataTitle === pdpAppDataTitle && (indexToRemove = index)
    }), indexToRemove !== -1 && viewedProducts.splice(indexToRemove, 1), viewedProducts = viewedProducts.filter(product => product.id !== productId), viewedProducts.unshift({
      id: productId,
      pdpAppDataTitle
    }), viewedProducts = viewedProducts.slice(0, this.#MAX_PRODUCTS), localStorage.setItem(this.#STORAGE_KEY, JSON.stringify(viewedProducts))
  }
  static clearProducts() {
    localStorage.removeItem(this.#STORAGE_KEY)
  }
  static getProducts() {
    return JSON.parse(localStorage.getItem(this.#STORAGE_KEY) || "[]")
  }
  static getProductIds() {
    if (!localStorage.getItem(this.#STORAGE_KEY)) return [];
    const productIds = [];
    return RecentlyViewed.getProducts().forEach(product => {
      productIds.push(product.id)
    }), productIds
  }
}
class LocalizationForm extends HTMLElement {
  constructor() {
    super(), this.elements = {
      input: this.querySelector('input[name="language_code"], input[name="country_code"]'),
      button: this.querySelector("button"),
      panel: this.querySelector("ul")
    }, this.addEventListener("click", this.toggleSelector.bind(this));
    let _this = this;
    document.addEventListener("keyup", this.onContainerKeyUp.bind(this)), document.addEventListener("click", function(e) {
      e.target.closest("localization-form") == null && _this.hidePanel()
    });
    const returnTo = this.querySelector('input[name="return_to"]');
    returnTo && (returnTo.value = window.location.pathname), this.addEventListener("click", event => {
      const linkElement = event.target.tagName === "A" ? event.target : event.target.closest("a");
      linkElement !== null && document.querySelector("banner-country-selector")?.setLocalStorage(linkElement.dataset.value)
    })
  }
  async scrollToSelectedCountry() {
    if (this.classList.contains("language-selector")) return;
    const selectedCountry = await this.checkForElement('.disclosure__item a[aria-current="true"]');
    if (selectedCountry) {
      const countryCode = selectedCountry.dataset.value,
        firstCountry = this.querySelector(`.disclosure__item a[data-value="${countryCode}"]`);
      this.querySelector(".js-country-list") !== null && firstCountry !== null && (this.querySelector(".js-country-list").scrollTop = firstCountry.offsetTop)
    }
  }
  hidePanel() {
    const button = this.elements.button,
      panel = this.elements.panel;
    button && button.setAttribute("aria-expanded", "false"), panel && panel.setAttribute("hidden", !0)
  }
  onContainerKeyUp(event) {
    event.key === "Escape" && this.elements.button.getAttribute("aria-expanded") === "true" && (this.hidePanel(), this.elements.button.focus())
  }
  onItemClick(event) {
    event.preventDefault();
    const form = this.querySelector("form");
    this.elements.input.value = event.currentTarget.dataset.value;
    let countryCodeStored = event.currentTarget.dataset.value;
    countryCodeStored = countryCodeStored.toLowerCase(), localStorage.setItem("country_code", countryCodeStored), form && form.submit()
  }
  toggleSelector() {
    const isPanelHidden = this.elements.panel.getAttribute("hidden"),
      isButtonExpanded = this.elements.button.getAttribute("aria-expanded") === "true";
    isPanelHidden == null && isButtonExpanded ? this.hidePanel() : (this.elements.panel.removeAttribute("hidden"), this.elements.button.setAttribute("aria-expanded", "true"), this.focus(), this.scrollToSelectedCountry())
  }
  async checkForElement(selector, interval = 50, timeout = 4e3) {
    try {
      return await new Promise((resolve, reject) => {
        const checkInterval = setInterval(() => {
          const element = this.querySelector(selector);
          if (element) {
            clearInterval(checkInterval), resolve(element);
            return
          }
        }, interval);
        setTimeout(() => {
          this.querySelector(selector) || (clearInterval(checkInterval), reject(`"${selector}" not found after ${timeout/1e3}s`))
        }, 6e3)
      })
    } catch (error) {
      console.log(error)
    }
  }
}
customElements.define("localization-form", LocalizationForm), document.body && boysAnnouncementBarObserver.observe(document.body, {
  childList: !0,
  subtree: !0
});
async function loadProductsFromCollection({
  collectionHandle,
  hostSectionSelector = "#main-collection-product-grid",
  productGridSelector = "#product-grid",
  productCardSelector = "rebuilt-product-card",
  numProducts = 10,
  firstProductIndex = 0,
  replaceExistingCards = !1,
  updateURL = !1,
  urlParams = {},
  callback = () => {}
}) {
  if (!collectionHandle) return;
  const hostSection = document.querySelector(hostSectionSelector),
    sectionId = hostSection?.closest(".shopify-section")?.id?.replace("shopify-section-", ""),
    productGrid = hostSection?.querySelector(productGridSelector);
  if (!(!hostSection || !sectionId || !productGrid)) try {
    const url = new URL(`/collections/${collectionHandle}`, location.origin);
    url.searchParams.set("section_id", sectionId);
    const html = await fetch(url).then(r => r.text()),
      incomingGrid = new DOMParser().parseFromString(html, "text/html").querySelector(productGridSelector);
    if (!incomingGrid) return;
    const newCards = [...incomingGrid.querySelectorAll(productCardSelector)].slice(firstProductIndex, firstProductIndex + numProducts);
    replaceExistingCards && (productGrid.innerHTML = ""), newCards.forEach(card => {
      const node = document.importNode(card, !0),
        li = document.createElement("li");
      li.className = "grid__item", li.appendChild(node), productGrid.appendChild(li)
    }), updateURL && updateURLwithParams(url, urlParams), callback()
  } catch (err) {
    console.error("loadProductsFromCollection failed:", err)
  }
}
window.loadProductsFromCollection = loadProductsFromCollection;

function updateURLwithParams(url, urlParams) {
  const localizedPath = `${window.Shopify.routes.root}${url.pathname.slice(1)}`,
    params = urlParams && Object.keys(urlParams).length > 0 ? "?" + Object.entries(urlParams).map(([k, v]) => `${k}=${v}`).join("&") : "";
  history.pushState({}, "", localizedPath + params)
}
window.updateURLwithParams = updateURLwithParams;

function scrollToSection(section, offset = 100) {
  const extra = window.matchMedia("(min-width: 768px)").matches ? 20 : 0,
    rect = section.getBoundingClientRect(),
    scrollTop = window.pageYOffset + rect.top - (offset + extra);
  window.scrollTo({
    top: scrollTop,
    behavior: "smooth"
  })
}
window.scrollToSection = scrollToSection;
class UsoModal extends HTMLElement {
  connectedCallback() {
    const trigger = this.querySelector(".js-modal-trigger");
    trigger && trigger.addEventListener("click", () => this.openModal())
  }
  openModal() {
    const contentDiv = this.querySelector(".uso-modal-content");
    !contentDiv || this.querySelector(".js-modal-trigger").classList.contains("js-product-star-rating") || customElements.whenDefined("dynamic-modal").then(() => {
      const DynamicModalClass = customElements.get("dynamic-modal");
      if (!DynamicModalClass || typeof DynamicModalClass.getInstance != "function") return;
      const modal = DynamicModalClass.getInstance(),
        modalContent = modal.querySelector(".dynamic-modal__content");
      modalContent && (modalContent.innerHTML = contentDiv.innerHTML, modal.open())
    })
  }
}
customElements.define("uso-modal", UsoModal);
class CartCrossSell extends HTMLElement {
  constructor() {
    super()
  }
  connectedCallback() {
    this.renderContent(), this.querySelector(".cart-cross-sell__pdp-tiles").style.minHeight = this.querySelector(".cart-cross-sell__pdp-tiles").offsetHeight + "px"
  }
  disconnectedCallback() {
    this.querySelectorAll(".js-see-all-btn").forEach(seeAllBtn => {
      seeAllBtn.removeEventListener("click", this.seeAllButtonClickHandler.bind(this))
    }), this.querySelectorAll('[name="menu-with-pdp-item"]').forEach(radio => {
      radio.removeEventListener("change", this.pdpItemChangeHandler.bind(this))
    }), this.querySelectorAll(".cart-cross-sell__view-cart").forEach(viewCartBtn => {
      viewCartBtn.removeEventListener("click", this.viewCartClickHandler.bind(this))
    })
  }
  renderContent() {
    let pdpTiles = "";
    const pdpItemsWrapper = document.querySelector("menu-with-pdp .menu-with-pdp-items-wrapper:not(.visually-hidden)");
    pdpItemsWrapper && (pdpTiles = pdpItemsWrapper.innerHTML), this.innerHTML = `
      <div class="cart-cross-sell__header">
        <span class="cart-cross-sell__header__product-title">
          <span class="js-added-product-title"></span>
        </span>
        <span class="cart-cross-sell__header__text">Added To Cart \u2705</span>
      </div>

      <div class="cart-cross-sell__pdp-tiles">
        ${pdpTiles}
      </div>

      <div class="cart-cross-sell__view-cart-wrap">
        <button class="cart-cross-sell__view-cart">
          View Cart
        </button>
      </div>
    `, this.closeAllDetails(), this.querySelectorAll(".cart-cross-sell__pdp-tiles > .menu-with-pdp-items__header h2").forEach(ele => {
      ele.innerHTML = `Shop More ${ele.innerHTML}`
    }), this.querySelectorAll('[name="menu-with-pdp-item"]:checked').forEach(radio => {
      radio.checked = !1
    }), this.querySelectorAll(".js-see-all-btn").forEach(seeAllBtn => {
      seeAllBtn.addEventListener("click", this.seeAllButtonClickHandler.bind(this))
    }), this.querySelectorAll('[name="menu-with-pdp-item"]').forEach(radio => {
      radio.addEventListener("change", this.pdpItemChangeHandler.bind(this))
    }), this.querySelectorAll(".cart-cross-sell__view-cart").forEach(viewCartBtn => {
      viewCartBtn.addEventListener("click", this.viewCartClickHandler.bind(this))
    });
    const dynamicModal = this.closest("dynamic-modal");
    if (dynamicModal) {
      const closeBtn = dynamicModal.querySelector(".dynamic-modal__close");
      closeBtn && closeBtn.addEventListener("click", this.viewCartClickHandler.bind(this));
      const overlay = dynamicModal.querySelector(".dynamic-modal__overlay");
      overlay && overlay.addEventListener("click", this.viewCartClickHandler.bind(this))
    }
  }
  seeAllButtonClickHandler(event) {
    event.preventDefault(), this.closeAllDetails()
  }
  closeAllDetails() {
    this.querySelectorAll("details[open]").forEach(detail => {
      detail.removeAttribute("open")
    })
  }
  pdpItemChangeHandler(event) {
    event.preventDefault();
    const value = event.target.value;
    document.querySelector("body").classList.remove("dynamic-modal-open");
    const offset = 91;
    document.querySelector("product-cards") ? window.scrollToElementV2("product-cards", offset) : window.scrollToElementV2("product-info", offset), setTimeout(function() {
      document.querySelector(`menu-with-pdp [name="menu-with-pdp-item"][value="${value}"]`).closest("label").click()
    }, 200), setTimeout(function() {
      document.querySelector("dynamic-modal")?.close()
    }, 400)
  }
  viewCartClickHandler(event) {
    event.preventDefault(), document.querySelector("dynamic-modal").close(), setTimeout(function() {
      document.querySelector("cart-drawer").open()
    }, 300)
  }
  updateProductTitle(productTitle) {
    this.querySelector(".js-added-product-title").textContent = productTitle
  }
}
customElements.define("cart-cross-sell", CartCrossSell);

function cookieRemover(cookieNames) {
  cookieNames.forEach(cookieName => {
    const isWildcard = cookieName.includes("*"),
      prefix = isWildcard ? cookieName.replace("*", "") : null,
      paths = ["/", window.location.pathname],
      domains = [".trueclassictees.com", "trueclassictees.com"];
    isWildcard ? document.cookie.split(";").map(cookie => cookie.trim()).filter(cookie => cookie.startsWith(prefix)).map(cookie => cookie.split("=")[0]).forEach(matchedName => {
      paths.forEach(path => {
        domains.forEach(domain => {
          document.cookie = `${matchedName}=; expires=Thu, 01 Jan 1970 00:00:00 UTC; path=${path}; domain=${domain}`
        })
      })
    }) : document.cookie.split(";").some(cookie => cookie.trim().startsWith(cookieName + "=")) && paths.forEach(path => {
      domains.forEach(domain => {
        document.cookie = `${cookieName}=; expires=Thu, 01 Jan 1970 00:00:00 UTC; path=${path}; domain=${domain}`
      })
    })
  })
}
async function fetchPromos() {
  const query = `
    query Promos {
      metaobjects(type: "promo", first: 100) {
        edges {
          node {
            nameField: field(key: "name") {
              value
            }
            holidayNameField: field(key: "holiday_name") {
              value
            }
            staticDiscountCodeField: field(key: "static_discount_code") {
              value
            }
            autoApplyDiscountField: field(key: "auto_apply_discount") {
              value
            }
            percentageDiscountField: field(key: "percentage_discount") {
              value
            }
            includedCountriesField: field(key: "included_countries") {
              value
            }
            excludedCountriesField: field(key: "excluded_countries") {
              value
            }
            startTimeField: field(key: "start_time") {
              value
            }
            endTimeField: field(key: "end_time") {
              value
            }
          }
        }
      }
    }
  `,
    endpoint = "/api/2025-07/graphql.json";
  try {
    const response = await fetch(endpoint, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "X-Shopify-Storefront-Access-Token": "b7cddfa2ac815edc1ce3062ba667fe38"
      },
      body: JSON.stringify({
        query
      })
    });
    if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`);
    const data = await response.json();
    if (data.errors) return console.error("GraphQL errors:", data.errors), null;
    {
      const userCountry = window.Shopify.country.toUpperCase();
      return filterPromosByCountryAndTime(data.data.metaobjects.edges, userCountry)
    }
  } catch (error) {
    return console.error("Error fetching promos:", error), null
  }
}

function filterPromosByCountryAndTime(promoEdges, userCountry) {
  const currentTime = Date.now();
  return promoEdges.filter(({
    node
  }) => {
    const includedCountries = node.includedCountriesField?.value || "",
      excludedCountries = node.excludedCountriesField?.value || "",
      startTime = node.startTimeField?.value || "",
      endTime = node.endTimeField?.value || "",
      includedList = includedCountries.split(",").map(c => c.trim().toUpperCase()).filter(c => c),
      excludedList = excludedCountries.split(",").map(c => c.trim().toUpperCase()).filter(c => c);
    if (!(includedList.length === 0 && excludedList.length === 0 || includedList.length > 0 && includedList.includes(userCountry) || includedList.length === 0 && !excludedList.includes(userCountry))) return !1;
    const startTimeMs = startTime ? new Date(startTime).getTime() : null,
      endTimeMs = endTime ? new Date(endTime).getTime() : null;
    return !(startTimeMs && currentTime < startTimeMs || endTimeMs && currentTime > endTimeMs)
  }).map(({
    node
  }) => ({
    name: node.nameField?.value || "",
    holidayName: node.holidayNameField?.value || "",
    percentageDiscount: node.percentageDiscountField?.value || "",
    staticDiscountCode: node.staticDiscountCodeField?.value || "",
    autoApplyDiscount: node.autoApplyDiscountField?.value || ""
  }))
}
async function applyPromoCode(promoCode) {
  if (!promoCode) return console.error("No promo code provided");
  if ((await fetch(`${window.Shopify.routes.root}discount/${promoCode}`, {
      method: "GET",
      headers: {
        "Content-Type": "application/json"
      }
    })).ok) {
    const expires = new Date(Date.now() + 6048e5).toUTCString();
    document.cookie = `applied_promo=${promoCode}; expires=${expires}; path=/`, console.log(`${promoCode} applied`)
  }
}
async function fetchAndApplyPromoCode() {
  const promos = await fetchPromos();
  if (!promos || promos.length === 0) return;
  const promo = promos[0];
  !promo.staticDiscountCode || promo.autoApplyDiscount !== "true" || isPromoCodeApplied(promo.staticDiscountCode) || await applyPromoCode(promo.staticDiscountCode)
}

function isPromoCodeApplied(promoCode) {
  if (!promoCode) return !1;
  let applied = !1;
  return Shopify.discountApplications.forEach(discountApplication => {
    if (promoCode.toUpperCase() === discountApplication.title.toUpperCase()) return applied = !0, !0
  }), applied
}

function findMenuWithPdpElement(containerSelector = "menu-with-pdp") {
  const scrollTarget = document.querySelector(containerSelector);
  if (scrollTarget?.matches("menu-with-pdp")) return scrollTarget;
  if (scrollTarget) {
    const nestedMenu = scrollTarget.querySelector("menu-with-pdp");
    if (nestedMenu) return nestedMenu;
    const ancestorMenu = scrollTarget.closest("menu-with-pdp");
    if (ancestorMenu) return ancestorMenu
  }
  return document.querySelector("menu-with-pdp")
}

function openMenuCategoryByHandle(categoryHandle, containerSelector = "menu-with-pdp", productCardTitle = "", menuItemProductUrl = "") {
  const menuWithPdp = findMenuWithPdpElement(containerSelector);
  if (!menuWithPdp) return !1;
  if (!categoryHandle && menuItemProductUrl && typeof menuWithPdp.selectMenuItemByProductUrl == "function") return menuWithPdp.selectMenuItemByProductUrl(menuItemProductUrl, {
    productCardTitle
  });
  if (!categoryHandle && productCardTitle) {
    if (typeof menuWithPdp.queueProductCardSelectionByTitle == "function") return menuWithPdp.queueProductCardSelectionByTitle(productCardTitle), !0;
    if (typeof menuWithPdp.selectProductCardByTitle == "function") return menuWithPdp.selectProductCardByTitle(productCardTitle)
  }
  return categoryHandle && typeof menuWithPdp.openCategoryByHandle == "function" ? menuWithPdp.openCategoryByHandle(categoryHandle, productCardTitle, menuItemProductUrl) : !1
}
window.findMenuWithPdpElement = findMenuWithPdpElement, window.openMenuCategoryByHandle = openMenuCategoryByHandle;

function scrollToElementV2(selector, offset = 0) {
  const element = document.querySelector(selector);
  if (!element) {
    console.warn(`Element with selector "${selector}" not found.`);
    return
  }
  requestAnimationFrame(() => {
    requestAnimationFrame(() => {
      const offsetPosition = element.getBoundingClientRect().top + window.pageYOffset - offset;
      window.scrollTo({
        top: offsetPosition,
        behavior: "smooth"
      })
    })
  })
}
window.scrollToElementV2 = scrollToElementV2;

function checkRecartSubscription() {
  const optinToolIds = ["69a03cf3f13eb2304947639a", "69a03d55f13eb230494763a5", "69a03c80f13eb2304947638f", "69a03933f13eb23049476382", "69a037e8f13eb23049476374", "69a03797f13eb23049476365", "6994ddcce319f84c0acabd03", "6997109b2d2daa8afd963abd", "69943a4cec604a92e399b22b", "69942d50e806c1cd359502d5", "699710222d2daa8afd963ab5", "69410d0b9421df67fcba7e21", "69410deb9421df67fcba7e54", "69410e6a9421df67fcba7e69", "69c280224f4274701d41de34", "69c280534f4274701d41de3b", "69c280854f4274701d41de47", "69c280b64f4274701d41de54", "69c281034f4274701d41de5e", "69c281224f4274701d41de6b"];
  let attempts = 0;
  const maxAttempts = 10,
    interval = setInterval(() => {
      attempts++;
      const recart = window._recart;
      if (recart) {
        clearInterval(interval);
        const hasSubscribed = optinToolIds.some(id => recart.hasSubscribedToOptinTool(id));
        window.hasSubscribedWithRecart = hasSubscribed, document.dispatchEvent(new CustomEvent("recart:subscriptionChecked"))
      } else attempts >= maxAttempts && (clearInterval(interval), console.error("Recart not found after", maxAttempts, "attempts"))
    }, 500)
}
document.addEventListener("DOMContentLoaded", () => checkRecartSubscription());

function markVideoFallbackImagesDecorative(root = document) {
  root.querySelectorAll("video > img:not([alt])").forEach(function(img) {
    img.setAttribute("alt", ""), img.setAttribute("role", "presentation")
  })
}
document.addEventListener("DOMContentLoaded", () => markVideoFallbackImagesDecorative());

function initAccordions() {
  const accordionTabs = document.querySelectorAll(".accordion__tab");
  if (!accordionTabs.length) return;
  const panels = document.querySelectorAll(".accordion__panel");
  accordionTabs.forEach(function(tab, i) {
    const panel = panels[i];
    panel && (tab.setAttribute("id", `accordion-tab-${i}`), panel.setAttribute("id", `accordion-panel-${i}`), panel.setAttribute("aria-labelledby", tab.id), tab.addEventListener("click", function() {
      const isExpanded = tab.getAttribute("aria-expanded") === "true",
        isSelected = tab.getAttribute("aria-selected") === "true";
      tab.setAttribute("aria-expanded", !isExpanded), tab.setAttribute("aria-selected", !isSelected), tab.classList.toggle("active"), tab.classList.toggle("accordion__tab--active"), panel.classList.toggle("accordion__panel--active")
    }))
  })
}
initAccordions();

function focusFormErrors() {
  const errorList = document.querySelector("form .errors");
  if (!errorList || errorList.children.length === 0) return;
  const focusTarget = errorList.parentElement.querySelector("[data-error-message]") || errorList;
  focusTarget.focus(), focusTarget !== document.activeElement && (focusTarget.setAttribute("tabindex", "-1"), focusTarget.focus())
}
focusFormErrors(), window.TcSizePreferences || (window.TcSizePreferences = (() => {
  const STORAGE_KEY = "tc_sizes";

  function normalizeSize(value) {
    return String(value || "").trim().toUpperCase().replace(/\s+/g, "")
  }

  function getTopSizeAliases(size) {
    const normalizedSize = normalizeSize(size),
      aliases = {
        XS: ["XS", "XSM", "X-SMALL", "EXTRASMALL"],
        S: ["S", "SM", "SMALL"],
        M: ["M", "MD", "MEDIUM"],
        L: ["L", "LG", "LARGE"],
        XL: ["XL", "X-LARGE", "XLG", "EXTRALARGE"],
        "2XL": ["2XL", "XXL", "2X", "2XLG", "2X-LARGE", "XX-LARGE"],
        "3XL": ["3XL", "XXXL", "3X", "3XLG", "3X-LARGE", "XXX-LARGE"],
        "4XL": ["4XL", "XXXXL", "4X", "4XLG", "4X-LARGE", "XXXX-LARGE"]
      };
    return Array.from(new Set([normalizedSize].concat(aliases[normalizedSize] || [])))
  }

  function parseMetafieldSizes(raw) {
    try {
      return raw ? JSON.parse(raw) : null
    } catch {
      return null
    }
  }

  function readStoredSizes() {
    try {
      const raw = window.localStorage.getItem(STORAGE_KEY);
      return raw ? JSON.parse(raw) : null
    } catch (error) {
      return console.warn("Unable to read stored size preference", error), null
    }
  }

  function writeStoredSizes(sizes) {
    try {
      window.localStorage.setItem(STORAGE_KEY, JSON.stringify(sizes))
    } catch (error) {
      console.warn("Unable to persist size preference", error)
    }
  }

  function mergeStoredSizes(patch) {
    const sizes = Object.assign(readStoredSizes() || {}, patch);
    return writeStoredSizes(sizes), sizes
  }

  function getEffectiveSizes(metafieldSizes) {
    const local = readStoredSizes();
    return local || (metafieldSizes ? (writeStoredSizes(metafieldSizes), metafieldSizes) : null)
  }

  function pushToKlaviyo(sizes) {
    try {
      window.klaviyo = window.klaviyo || [], klaviyo.identify({
        "Preferred Top Size": sizes.top || "",
        "Preferred Bottom Waist": sizes.bottomWaist || "",
        "Preferred Bottom Length": sizes.bottomLength || "",
        "Preferred Top Length": sizes.topLength || ""
      })
    } catch (error) {
      console.warn("Unable to push sizes to Klaviyo", error)
    }
  }

  function createCartSyncQueue({
    routesRoot,
    attributeKey = "tc_preferred_sizes",
    baseline = null,
    debounceMs = 400
  } = {}) {
    let pending = null,
      debounceTimer = null,
      queue = Promise.resolve(),
      lastSynced = baseline;

    function sizesEqual(a, b) {
      return !a || !b ? !1 : a.top === b.top && a.bottomWaist === b.bottomWaist && a.bottomLength === b.bottomLength && a.topLength === b.topLength
    }
    async function flush() {
      const sizes = pending;
      if (pending = null, !!sizes && !sizesEqual(lastSynced, sizes)) try {
        await fetch(`${routesRoot}cart/update.js`, {
          method: "POST",
          headers: {
            "Content-Type": "application/json"
          },
          body: JSON.stringify({
            attributes: {
              [attributeKey]: JSON.stringify(sizes)
            }
          })
        }), lastSynced = {
          ...sizes
        }
      } catch (error) {
        console.warn("Unable to sync sizes to cart attributes", error)
      }
    }
    return {
      schedule(sizes) {
        pending = sizes, window.clearTimeout(debounceTimer), debounceTimer = window.setTimeout(() => {
          queue = queue.then(flush)
        }, debounceMs)
      }
    }
  }
  let defaultCartSyncQueue = null;

  function getDefaultCartSyncQueue() {
    if (!defaultCartSyncQueue) {
      const metafieldEl = document.querySelector("[data-metafield-sizes]"),
        baseline = metafieldEl ? parseMetafieldSizes(metafieldEl.dataset.metafieldSizes) : null;
      defaultCartSyncQueue = createCartSyncQueue({
        routesRoot: window.Shopify?.routes?.root || "/",
        baseline
      })
    }
    return defaultCartSyncQueue
  }

  function commitSizePreference(patch) {
    const sizes = mergeStoredSizes(patch);
    return pushToKlaviyo(sizes), getDefaultCartSyncQueue().schedule(sizes), sizes
  }
  const PRODUCT_TYPE_SIZE_CATEGORY = {
      "short sleeve crew": "top",
      "v-neck": "top",
      polo: "top",
      henley: "top",
      "long sleeve crew": "top",
      shirts: "top",
      "active ss crew": "top",
      "active ls crew": "top",
      hood: "top",
      "quarter zip": "top",
      "fleece crew": "top",
      hoodie: "top",
      "zip hoodie": "top",
      jacket: "top",
      jackets: "top",
      "sweater crew": "top",
      "sweater hoodie": "top",
      puffers: "top",
      "sleeveless crew": "top",
      tank: "top",
      "ss crew": "top",
      "ls crew": "top",
      "crew neck tee": "top",
      "v-neck tee": "top",
      "short sleeve v-neck": "top",
      "long sleeve v-neck": "top",
      "long sleeve button down": "top",
      "shirts & tops": "top",
      "structured blazer": "top",
      "chino shorts": "bottom",
      "chino pants": "bottom",
      "active shorts": "bottom",
      "active joggers": "bottom",
      "fleece joggers": "bottom",
      "fleece shorts": "bottom",
      "swim trunks": "bottom",
      "slim denim": "bottom",
      "straight denim": "bottom",
      "commuter pants": "bottom",
      sweatpants: "bottom",
      joggers: "bottom",
      pants: "bottom",
      "linen shorts": "bottom",
      chinos: "bottom",
      "comfort chino short": "bottom",
      jeans: "bottom",
      shorts: "bottom",
      "boxer briefs": "skip",
      "boxer trunks": "skip",
      socks: "skip",
      "no show socks": "skip",
      "ankle socks": "skip",
      "half crew socks": "skip",
      "active socks": "skip",
      hats: "skip",
      hat: "skip",
      belts: "skip",
      sunglasses: "skip",
      bags: "skip",
      wallet: "skip",
      slippers: "skip",
      scarves: "skip",
      "gift cards": "skip",
      "gift card": "skip",
      "cash back": "skip",
      memberships: "skip",
      subscriptions: "skip",
      "variety packs": "skip",
      boxer: "skip",
      underwear: "skip",
      packs: "skip",
      "custom pack": "skip",
      "gift wrap": "skip"
    },
    SIZE_CATEGORY_KEYWORDS = {
      skip: ["boxer", "sock", "hat", "belt", "sunglass", "bag", "wallet", "slipper", "scarf", "gift", "membership", "subscription", "variety pack", "pack", "cash back", "underwear"],
      bottom: ["shorts", "pant", "jogger", "denim", "jean", "chino", "trunk"],
      top: ["crew", "polo", "henley", "shirt", "hoodie", "hood", "zip", "jacket", "sweater", "tank", "tee", "blazer", "puffer", "v-neck"]
    };

  function getOptionSizeKey(optionName) {
    const normalized = String(optionName || "").trim().toLowerCase();
    return normalized.includes("waist") ? "bottomWaist" : normalized.includes("length") ? "bottomLength" : "top"
  }

  function normalizeProductType(value) {
    return String(value || "").trim().toLowerCase().replace(/\btall\b/g, "").replace(/\s+/g, " ").trim()
  }

  function getSizeCategoryForProductType(productType) {
    const normalized = normalizeProductType(productType);
    if (!normalized) return "skip";
    if (PRODUCT_TYPE_SIZE_CATEGORY[normalized]) return PRODUCT_TYPE_SIZE_CATEGORY[normalized];
    for (const category of ["skip", "bottom", "top"])
      if (SIZE_CATEGORY_KEYWORDS[category].some(keyword => normalized.includes(keyword))) return category;
    return "skip"
  }

  function extractSizePatchFromOptions(optionsWithValues, category) {
    const options = Array.isArray(optionsWithValues) ? optionsWithValues : [],
      findValue = regex => options.find(option => regex.test(option?.name || ""))?.value;
    if (category === "top") {
      const size = findValue(/size/i);
      return size ? {
        top: size
      } : null
    }
    if (category === "bottom") {
      const patch = {},
        waist = findValue(/waist/i),
        length = findValue(/length|inseam/i);
      return waist && (patch.bottomWaist = waist), length && (patch.bottomLength = length), Object.keys(patch).length ? patch : null
    }
    return null
  }

  function applyCartAddResponseSizes(data) {
    if (!data) return;
    (Array.isArray(data.items) ? data.items : [data]).forEach(item => {
      const category = getSizeCategoryForProductType(item?.product_type);
      if (category === "skip") return;
      const patch = extractSizePatchFromOptions(item?.options_with_values, category);
      patch && commitSizePreference(patch)
    })
  }

  function getMajoritySize(selections) {
    const counts = {};
    let majoritySize = null;
    return (Array.isArray(selections) ? selections : []).forEach(selection => {
      const size = selection?.title;
      size && (counts[size] = (counts[size] || 0) + 1, (!majoritySize || counts[size] > counts[majoritySize]) && (majoritySize = size))
    }), majoritySize
  }

  function applyBundleSelectionSizes(selections) {
    const majoritySize = getMajoritySize(selections);
    return majoritySize ? commitSizePreference({
      top: majoritySize
    }) : null
  }
  return {
    STORAGE_KEY,
    normalizeSize,
    getTopSizeAliases,
    parseMetafieldSizes,
    readStoredSizes,
    writeStoredSizes,
    mergeStoredSizes,
    getEffectiveSizes,
    pushToKlaviyo,
    createCartSyncQueue,
    commitSizePreference,
    getOptionSizeKey,
    getSizeCategoryForProductType,
    applyCartAddResponseSizes,
    getMajoritySize,
    applyBundleSelectionSizes
  }
})());

function encodeCartPermalinkProperties(properties) {
  const json = JSON.stringify(properties);
  return btoa(unescape(encodeURIComponent(json))).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "")
}

function goToShopPay(variantId, quantity = 1, encodedProperties = "", openInNewTab = !1) {
  let url = `${window.Shopify.routes.root}cart/${variantId}:${quantity}?payment=shop_pay`;
  if (encodedProperties && (url += `&properties=${encodedProperties}`), openInNewTab) {
    window.open(url, "_blank");
    return
  }
  window.location.href = url
}

function goToShopPayFromForm(button) {
  const form = button.closest("form");
  if (!form || form.querySelector('button[type="submit"]')?.disabled) return;
  const idInput = form.querySelector('input[name="id"]'),
    variantId = idInput?.value;
  if (!variantId || idInput.disabled) return;
  const quantityInput = document.querySelector(`[name="quantity"][form="${form.id}"]:not([disabled])`),
    quantity = Number(quantityInput?.value) || 1,
    liveStreamInput = form.querySelector('input[name="properties[_live_stream]"]'),
    productInfo = button.closest("product-info") || button.closest("quick-add-product-info"),
    liveStream = liveStreamInput?.value || productInfo?.dataset.liveStream;
  let encodedProperties = "";
  liveStream && (encodedProperties = encodeCartPermalinkProperties({
    _live_stream: liveStream
  }), typeof reportLiveAddToCart == "function" && reportLiveAddToCart({
    pageHandle: liveStream,
    productId: productInfo?.dataset.productId,
    variantId,
    productTitle: productInfo?.dataset.productTitle,
    variantTitle: productInfo?.dataset.selectedSize
  })), button.closest("quick-modal")?.close(), goToShopPay(variantId, quantity, encodedProperties, !0)
}
//# sourceMappingURL=/cdn/shop/t/645/assets/global.js.map?v=15453002229215752321790891018