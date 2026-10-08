class pu extends HTMLElement {
  constructor() {
    super(), this.target = void 0, this.connected = !1, this._variantId = this.getAttribute(uu.VariantId) || lu(), this._sellingPlanId = this.getAttribute(uu.SellingPlanId), this.preMounted = !1, this.prepareShadowRoot()
  }
  static get observedAttributes() {
    return [...Object.values(uu)]
  }
  attributeChangedCallback(e, t, n) {
    e === uu.VariantId && (this.variantId = n), e === uu.SellingPlanId && (this.sellingPlanId = n), e === uu.PreMounted && (this.preMounted = n)
  }
  get variantId() {
    return this._variantId
  }
  set variantId(e) {
    this._variantId !== e && (this._variantId = e ? parseInt(e, 10) : null, this.connected && this.render())
  }
  get sellingPlanId() {
    return this._sellingPlanId
  }
  set sellingPlanId(e) {
    this._sellingPlanId !== e && (this._sellingPlanId = e ? parseInt(e, 10) : null, this.connected && this.render())
  }
  connectedCallback() {
    this.connected && this.preMounted || (this.connected = !0, this.render())
  }
  disconnectedCallback() {
    this.preMounted || this.teardown()
  }
  recoverAfterFrozenPrototypeError() {
    this.style.display = "none", this.teardown()
  }
  teardown() {
    this.connected && (this.connected = !1, wt(this.target))
  }
  render() {
    const e = this.shadowRoot;
    wt(this.target), me(Vr(au, {
      shadowRoot: e,
      variantId: this.variantId,
      sellingPlanId: this.sellingPlanId
    }), this.target)
  }
  prepareShadowRoot() {
    var e;
    const t = null != (e = this.shadowRoot) ? e : this.attachShadow({
      mode: "open",
      delegatesFocus: !0
    });
    t.innerHTML = "", t.append(...Lr()), this.target = document.createElement("div"), t.appendChild(this.target)
  }
}