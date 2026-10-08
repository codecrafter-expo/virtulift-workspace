// source: https://www.trueclassictees.com/cdn/shop/t/645/assets/product-gallery.js?v=137741686195485508971786645668
if (!customElements.get("product-gallery")) {
  class ProductGallery extends HTMLElement {
    constructor() {
      super(), this.swiper = null, this.swiperThumbs = null, this.pairedMobileSlide = null, this.unpairedFirstSlide = null, this.unpairedSecondSlide = null, this.mobilePairMql = null, this.mediaInitialSlide = null
    }
    connectedCallback() {
      this.productInfo = this.closest("product-info"), this.swiperElement = this.querySelector(".js-swiper"), this.swiperThumbsElement = this.querySelector(".js-swiper-thumbs"), this.productMediaSize = this.dataset.productMediaSize;
      const selectedVariantImagePosition = Number(this.productInfo?.dataset?.selectedVariantImagePosition || 0);
      this.selectedVariantImagePosition = Number.isNaN(selectedVariantImagePosition) ? 0 : selectedVariantImagePosition, this.mobilePairMql = window.matchMedia("(max-width: 500px)"), this.onMobilePairMqlChange = this.handleMobilePairMqlChange.bind(this), this.mobilePairMql.addEventListener("change", this.onMobilePairMqlChange), this.setInitialSlidePresentation(this.prepareSlidesForViewport()), this.initThumbs(), setTimeout(() => {
        this.init(), this.zoomGalleryDesktop()
      }, 500)
    }
    disconnectedCallback() {
      this.mobilePairMql?.removeEventListener("change", this.onMobilePairMqlChange)
    }
    init() {
      const swiperNextButton = this.querySelector(".js-swiper-button-next"),
        swiperPrevButton = this.querySelector(".js-swiper-button-prev"),
        swiperPagination = this.querySelector(".swiper-pagination");
      if (!this.swiperElement) return;
      const initialSlide = this.prepareSlidesForViewport();
      this.setInitialSlidePresentation(initialSlide);
      const isCustomPackGallery = !!this.closest("t-custom-pack"),
        customPackSlidesPerView = 2.25,
        customPackMobileSpace = 4,
        customPackDesktopSpace = 8,
        isCvpHeroGallery = !!this.closest(".curated-variety-packs__hero-gallery"),
        cvpMobileSlidesPerView = 1.2,
        cvpMobileSpace = 0,
        isPairedMobileLayout = !!this.pairedMobileSlide?.parentNode,
        mobileSlidesPerView = isCustomPackGallery ? customPackSlidesPerView : isCvpHeroGallery ? cvpMobileSlidesPerView : 1;
      this.swiper = new Swiper(this.swiperElement, {
        initialSlide,
        slidesPerView: mobileSlidesPerView,
        autoHeight: isPairedMobileLayout,
        spaceBetween: isCustomPackGallery ? customPackMobileSpace : isCvpHeroGallery ? cvpMobileSpace : 0,
        loop: !0,
        a11y: {
          slideRole: "listitem"
        },
        navigation: {
          nextEl: swiperNextButton,
          prevEl: swiperPrevButton
        },
        pagination: {
          el: swiperPagination,
          type: "progressbar"
        },
        thumbs: {
          swiper: isPairedMobileLayout || !this.swiperThumbsElement ? null : this.swiperThumbs
        },
        breakpoints: {
          500: {
            slidesPerView: mobileSlidesPerView,
            spaceBetween: isCustomPackGallery ? customPackMobileSpace : isCvpHeroGallery ? cvpMobileSpace : 2
          },
          601: {
            slidesPerView: isCustomPackGallery ? customPackSlidesPerView : 1,
            spaceBetween: isCustomPackGallery ? customPackMobileSpace : 2
          },
          768: {
            slidesPerView: isCustomPackGallery ? customPackSlidesPerView : 1,
            spaceBetween: isCustomPackGallery ? customPackDesktopSpace : 2
          }
        },
        on: {
          afterInit: () => {
            setTimeout(() => {
              swiperPrevButton.classList.remove("loading"), swiperNextButton.classList.remove("loading"), this.swiperElement.classList.remove("loading")
            }, 100)
          }
        }
      }), window.enablePdpDesktopSwiperMousewheel(this.swiper)
    }
    getInitialSlide() {
      const swatchChanged = this.productInfo?.swatchChanged || !1,
        useFirstImageOnLoad = this.dataset.useFirstImageOnLoad === "true",
        isPackProduct = (this.productInfo?.dataset?.productPackSize || "Single") !== "Single",
        useFirstImageForPacks = this.dataset.useFirstImageForPacks === "true" || this.isInitialFlashDealPdpGallery();
      let initialSlide = 0;
      return isPackProduct && useFirstImageForPacks ? initialSlide = 0 : this.selectedVariantImagePosition > 1 ? initialSlide = this.selectedVariantImagePosition : useFirstImageOnLoad || !isPackProduct || swatchChanged ? initialSlide = 0 : initialSlide = 1, isPackProduct && initialSlide === 0 && this.swiperElement?.querySelector(".swiper-wrapper > .swiper-slide:first-child")?.classList.contains("js-carousel-video") && (initialSlide = 1), this.normalizeInitialSlide(initialSlide)
    }
    normalizeInitialSlide(initialSlide) {
      const slideCount = this.swiperElement?.querySelectorAll(".swiper-wrapper > .swiper-slide").length || 0,
        lastSlideIndex = Math.max(slideCount - 1, 0),
        normalizedInitialSlide = Number(initialSlide);
      return Number.isNaN(normalizedInitialSlide) || normalizedInitialSlide < 0 ? 0 : Math.min(normalizedInitialSlide, lastSlideIndex)
    }
    isExcludedFromMobilePairing() {
      return !!this.closest("t-custom-pack, .curated-variety-packs, [data-cvp-hero-gallery], [data-cvp-product-gallery], [data-cvp-focus-gallery]")
    }
    shouldPairFirstMobileSlides() {
      return this.isExcludedFromMobilePairing() || !this.mobilePairMql?.matches ? !1 : this.getUnpairedSlideCount() >= 2
    }
    getUnpairedSlideCount() {
      const currentCount = this.swiperElement?.querySelectorAll(".swiper-wrapper > .swiper-slide").length || 0;
      return this.pairedMobileSlide?.parentNode ? currentCount + 1 : currentCount
    }
    toSwiperSlideIndex(mediaIndex) {
      return this.pairedMobileSlide?.parentNode ? mediaIndex <= 1 ? 0 : mediaIndex - 1 : mediaIndex
    }
    getDirectSlides(wrapper) {
      const slides = [];
      if (!wrapper) return slides;
      for (const child of wrapper.children) child.classList.contains("swiper-slide") && slides.push(child);
      return slides
    }
    createPairedItem(slide) {
      const item = document.createElement("div");
      for (item.className = "liquid-pdp__gallery-paired-item"; slide.firstChild;) item.appendChild(slide.firstChild);
      return item
    }
    restoreSlideFromPairedItem(slide, item) {
      if (!(!slide || !item))
        for (; item.firstChild;) slide.appendChild(item.firstChild)
    }
    clearPairedSlideRefs() {
      this.pairedMobileSlide = null, this.unpairedFirstSlide = null, this.unpairedSecondSlide = null, this.classList.remove("has-paired-mobile-slide")
    }
    pairFirstTwoMobileSlides() {
      if (this.pairedMobileSlide?.parentNode) return;
      this.clearPairedSlideRefs();
      const wrapper = this.swiperElement?.querySelector(".swiper-wrapper"),
        slides = this.getDirectSlides(wrapper);
      if (slides.length < 2) return;
      const firstSlide = slides[0],
        secondSlide = slides[1],
        pairedSlide = document.createElement("li");
      pairedSlide.className = "swiper-slide js-paired-mobile-slide";
      const pairedItems = document.createElement("div");
      pairedItems.className = "liquid-pdp__gallery-paired-items", pairedItems.appendChild(this.createPairedItem(firstSlide)), pairedItems.appendChild(this.createPairedItem(secondSlide)), pairedSlide.appendChild(pairedItems), wrapper.insertBefore(pairedSlide, firstSlide), firstSlide.remove(), secondSlide.remove(), this.pairedMobileSlide = pairedSlide, this.unpairedFirstSlide = firstSlide, this.unpairedSecondSlide = secondSlide, this.classList.add("has-paired-mobile-slide")
    }
    unpairFirstTwoMobileSlides() {
      const pairedSlide = this.pairedMobileSlide;
      if (!pairedSlide?.parentNode) {
        this.clearPairedSlideRefs();
        return
      }
      const pairedItems = pairedSlide.querySelectorAll(":scope > .liquid-pdp__gallery-paired-items > .liquid-pdp__gallery-paired-item");
      this.restoreSlideFromPairedItem(this.unpairedFirstSlide, pairedItems[0]), this.restoreSlideFromPairedItem(this.unpairedSecondSlide, pairedItems[1]), pairedSlide.parentNode.insertBefore(this.unpairedFirstSlide, pairedSlide), pairedSlide.parentNode.insertBefore(this.unpairedSecondSlide, pairedSlide), pairedSlide.remove(), this.clearPairedSlideRefs()
    }
    prepareSlidesForViewport() {
      const wantsPair = this.shouldPairFirstMobileSlides(),
        isPaired = !!this.pairedMobileSlide?.parentNode;
      return wantsPair && isPaired && this.mediaInitialSlide != null ? this.normalizeInitialSlide(this.toSwiperSlideIndex(this.mediaInitialSlide)) : (this.unpairFirstTwoMobileSlides(), this.mediaInitialSlide = this.getInitialSlide(), wantsPair && this.pairFirstTwoMobileSlides(), this.normalizeInitialSlide(this.toSwiperSlideIndex(this.mediaInitialSlide)))
    }
    handleMobilePairMqlChange() {
      if (this.swiper) {
        this.swiper.destroy(!0, !0), this.swiper = null, this.init(), this.zoomGalleryDesktop();
        return
      }
      this.setInitialSlidePresentation(this.prepareSlidesForViewport())
    }
    setInitialSlidePresentation(initialSlide) {
      const normalizedInitialSlide = this.normalizeInitialSlide(initialSlide);
      this.dataset.initialSlideIndex = String(normalizedInitialSlide), this.style.setProperty("--product-gallery-initial-slide-index", normalizedInitialSlide);
      const updateSlides = (swiperElement, useThumbActiveClass = !1) => {
        swiperElement?.querySelectorAll(".swiper-wrapper > .swiper-slide").forEach((slide, index) => {
          const isInitialSlide = index === normalizedInitialSlide;
          slide.classList.toggle("is-initial-gallery-slide", isInitialSlide), useThumbActiveClass && slide.classList.toggle("swiper-slide-thumb-active", isInitialSlide)
        })
      };
      updateSlides(this.swiperElement), updateSlides(this.swiperThumbsElement, !0)
    }
    initThumbs() {
      this.swiperThumbsElement && (this.swiperThumbs = new Swiper(this.swiperThumbsElement, {
        spaceBetween: 12,
        slidesPerView: 5.5,
        direction: "vertical",
        a11y: {
          slideRole: "listitem"
        }
      }), window.enablePdpDesktopSwiperMousewheel(this.swiperThumbs))
    }
    isInitialFlashDealPdpGallery() {
      const isWeeklyDealsPath = window.location.pathname.includes("/pages/weekly-deals"),
        isWeeklyDealProduct = this.productInfo?.dataset?.isWeeklyDeal === "true",
        isMainPdpGallery = !!this.closest(".shopify-section.liquid-pdp");
      return isWeeklyDealsPath && isWeeklyDealProduct && isMainPdpGallery
    }
    syncInitialSlideDataset(newContent) {
      newContent && (this.dataset.useFirstImageOnLoad = newContent.dataset.useFirstImageOnLoad || "false", this.dataset.useFirstImageForPacks = newContent.dataset.useFirstImageForPacks || "false", newContent.dataset.initialSlideIndex != null && (this.dataset.initialSlideIndex = newContent.dataset.initialSlideIndex))
    }
    zoomGalleryDesktop() {
      const ZoomConfig = {
        initialZoom: 3,
        minZoom: 1.25,
        maxZoom: 4,
        zoomSpeed: .01
      };
      this.swiperElement.querySelectorAll(".liquid-pdp__gallery-image").forEach(imageContainer => {
        const img = imageContainer.querySelector("img");
        img.draggable = !1, imageContainer.classList.add("zoomable-container"), img.classList.add("zoomable-img"), imageContainer.style.setProperty("--zoom", ZoomConfig.initialZoom);
        let zoomed = !1,
          currentZoom = ZoomConfig.initialZoom;
        imageContainer.addEventListener("mouseenter", () => {
          zoomed = !0, imageContainer.classList.add("zoomed")
        }), imageContainer.addEventListener("mousemove", e => {
          if (!zoomed) return;
          const rect = imageContainer.getBoundingClientRect(),
            percentageX = `${(e.clientX-rect.left)*100/rect.width}%`,
            percentageY = `${(e.clientY-rect.top)*100/rect.height}%`;
          imageContainer.style.setProperty("--zoom-pos-x", percentageX), imageContainer.style.setProperty("--zoom-pos-y", percentageY)
        }), imageContainer.addEventListener("mouseleave", () => {
          zoomed = !1, imageContainer.classList.remove("zoomed"), imageContainer.style.setProperty("--zoom", ZoomConfig.initialZoom), currentZoom = ZoomConfig.initialZoom
        })
      })
    }
    updateGallery(newContent) {
      if (!this.swiper) return;
      if (this.syncInitialSlideDataset(newContent), this.swiperThumbs) {
        const currentSlidesPerView2 = this.swiperThumbs.params.slidesPerView,
          swiperWrapper2 = this.swiperThumbsElement.querySelector(".swiper-wrapper");
        swiperWrapper2 && (swiperWrapper2.innerHTML = newContent.querySelector(".js-swiper-thumbs .swiper-wrapper").innerHTML, swiperWrapper2.querySelectorAll("video").forEach(video => {
          video.play().catch(error => {
            console.warn("Video autoplay failed:", error)
          })
        })), this.swiperThumbs.destroy(!0, !0), this.initThumbs(), this.swiperThumbs.params.slidesPerView = currentSlidesPerView2, this.swiperThumbs.update()
      }
      const currentSlidesPerView = this.swiper.params.slidesPerView,
        swiperWrapper = this.swiperElement.querySelector(".swiper-wrapper");
      swiperWrapper && (swiperWrapper.innerHTML = newContent.querySelector(".js-swiper .swiper-wrapper").innerHTML, swiperWrapper.querySelectorAll("video").forEach(video => {
        video.play().catch(error => {
          console.warn("Video autoplay failed:", error)
        })
      })), this.swiper.destroy(!0, !0), this.init(), this.swiper.params.slidesPerView = currentSlidesPerView, this.swiper.update(), this.swiper.slideTo(0, 0), this.zoomGalleryDesktop()
    }
    updateGalleryMedia(mediaArray, carouselVideo, videoData) {
      if (!this.swiper) return;
      if (this.swiperThumbs) {
        const currentSlidesPerView2 = this.swiperThumbs.params.slidesPerView,
          thumbsSwiperWrapper = this.swiperThumbsElement.querySelector(".swiper-wrapper");
        if (thumbsSwiperWrapper) {
          let getPreviewImageUrl2 = function(videoObj, familyVideo) {
            const src = videoObj?.preview_image?.src || familyVideo?.preview_image?.src;
            if (!src) return null;
            const sep = src.includes("?") ? "&" : "?";
            return `${src}${sep}width=100`
          };
          var getPreviewImageUrl = getPreviewImageUrl2;
          const currentCarouselVideo = this.swiperThumbsElement.querySelector(".js-carousel-video");
          let slidesHtml = mediaArray.map(media => media.media_type === "video" ? `
                <li class="swiper-slide">
                  <div class="liquid-pdp__gallery-video">
                    <video autoplay loop muted playsinline src="${media.src}"></video>
                  </div>
                </li>
              ` : `
              <li class="swiper-slide">
                <div class="liquid-pdp__gallery-image">
                  <img
                    src="${media.src}&width=100"
                    alt="${media.alt||""}"
                    loading="eager"
                    width="100"
                    height="100"
                  >
                </div>
              </li>
            `);
          const tempContainer = document.createElement("div");
          tempContainer.innerHTML = slidesHtml.join("");
          const playIconHtml = '<span class="video-thumb-play-icon"><svg viewBox="0 0 32 32" width="18" height="18" aria-hidden="true"><circle cx="16" cy="16" r="16" fill="rgba(0,0,0,0.5)"/><polygon points="13,9 25,16 13,23" fill="white"/></svg></span>';
          if (videoData && currentCarouselVideo) {
            const video_position = Number(videoData.video_position);
            if (video_position >= 0) {
              const slides = Array.from(tempContainer.children);
              slides.splice(video_position, 0, currentCarouselVideo), thumbsSwiperWrapper.innerHTML = "", slides.forEach(slide => thumbsSwiperWrapper.appendChild(slide))
            } else thumbsSwiperWrapper.innerHTML = slidesHtml.join("");
            const previewUrl = getPreviewImageUrl2(carouselVideo, videoData?.family_carousel_video);
            if (previewUrl) {
              const imgElement = currentCarouselVideo.querySelector("img");
              imgElement && (imgElement.src = previewUrl)
            } else {
              const oldSlide = thumbsSwiperWrapper.querySelector(".js-carousel-video");
              oldSlide && oldSlide.remove()
            }
          } else if (videoData && !currentCarouselVideo) {
            const video_position = Number(videoData.video_position),
              previewUrl = getPreviewImageUrl2(carouselVideo, videoData?.family_carousel_video);
            if (previewUrl && video_position >= 0) {
              const carouselVideoSlide = document.createElement("li");
              carouselVideoSlide.className = "swiper-slide js-carousel-video", carouselVideoSlide.innerHTML = `
                <div class="liquid-pdp__gallery-video">
                  <img src="${previewUrl}" alt="" loading="eager" width="100" height="125">
                  ${playIconHtml}
                </div>
              `;
              const slides = Array.from(tempContainer.children);
              slides.splice(video_position, 0, carouselVideoSlide), thumbsSwiperWrapper.innerHTML = "", slides.forEach(slide => thumbsSwiperWrapper.appendChild(slide))
            } else thumbsSwiperWrapper.innerHTML = slidesHtml.join("")
          } else thumbsSwiperWrapper.innerHTML = slidesHtml.join("");
          thumbsSwiperWrapper.querySelectorAll("video:not(.js-carousel-video video)").forEach(video => {
            video.playing || video.play().catch(error => {
              console.warn("Video autoplay failed:", error)
            })
          })
        }
        this.swiperThumbs.destroy(!0, !0), this.initThumbs(), this.swiperThumbs.params.slidesPerView = currentSlidesPerView2, this.swiperThumbs.update()
      }
      const currentSlidesPerView = this.swiper.params.slidesPerView;
      this.swiper.destroy(!0, !0), this.swiper = null, this.unpairFirstTwoMobileSlides();
      let hasVideoAtPosition0 = !1;
      const swiperWrapper = this.swiperElement.querySelector(".swiper-wrapper");
      if (swiperWrapper) {
        const currentCarouselVideo = this.swiperElement.querySelector(".js-carousel-video"),
          escapeHtml = (text = "") => String(text).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#39;"),
          getModelInfo = (altText = "") => altText.includes("MODEL_INFO") ? altText.split("MODEL_INFO: ").pop().trim() : "";
        let slidesHtml = mediaArray.map(media => {
          if (media.media_type === "video") return `
              <li class="swiper-slide">
                <div class="liquid-pdp__gallery-video">
                  <video autoplay loop muted playsinline src="${media.src}"></video>
                </div>
              </li>
            `;
          {
            const altText = media.alt || "",
              modelInfo = getModelInfo(altText),
              overlayHtml = modelInfo ? `<p class="gallery-image-text-overlay">${escapeHtml(modelInfo)}</p>` : "";
            return `
              <li class="swiper-slide">
                <div class="liquid-pdp__gallery-image">
                  <img
                    src="${media.src}&width=1420"
                    srcset="${media.src}&width=275 275w, ${media.src}&width=550 550w, ${media.src}&width=710 710w, ${media.src}&width=1420 1420w"
                    alt="${escapeHtml(altText)}"
                    loading="eager"
                    width="1420"
                    height="1420"
                  >
                  ${overlayHtml}
                </div>
              </li>
            `
          }
        });
        const tempContainer = document.createElement("div");
        if (tempContainer.innerHTML = slidesHtml.join(""), videoData && currentCarouselVideo) {
          const video_position = Number(videoData.video_position);
          if (video_position >= 0) {
            video_position === 0 && (hasVideoAtPosition0 = !0);
            const slides = Array.from(tempContainer.children);
            slides.splice(video_position, 0, currentCarouselVideo), swiperWrapper.innerHTML = "", slides.forEach(slide => swiperWrapper.appendChild(slide))
          } else swiperWrapper.innerHTML = slidesHtml.join("");
          const normalizeUrl = url => url.replace(/^\/\//, "https://"),
            videoElement = currentCarouselVideo.querySelector("video"),
            currentUrl = normalizeUrl(videoElement.src),
            familyVideoUrl = videoData?.family_carousel_video?.sources[0]?.url;
          if (carouselVideo) {
            const newUrl = normalizeUrl(carouselVideo?.sources[0]?.url);
            newUrl && currentUrl !== newUrl && (videoElement.src = carouselVideo?.sources[0]?.url, videoElement.load())
          } else if (familyVideoUrl) {
            const newUrl = normalizeUrl(familyVideoUrl);
            newUrl && currentUrl !== newUrl && (videoElement.src = familyVideoUrl, videoElement.load())
          } else {
            const oldVideo = swiperWrapper.querySelector(".js-carousel-video");
            oldVideo && oldVideo.remove(), hasVideoAtPosition0 = !1
          }
        } else if (videoData && !currentCarouselVideo) {
          const video_position = Number(videoData.video_position);
          let videoUrl = null;
          if (carouselVideo?.sources?.[0]?.url ? videoUrl = carouselVideo.sources[0].url : videoData?.family_carousel_video?.sources?.[0]?.url && (videoUrl = videoData.family_carousel_video.sources[0].url), videoUrl && video_position >= 0) {
            video_position === 0 && (hasVideoAtPosition0 = !0);
            const carouselVideoSlide = document.createElement("li");
            carouselVideoSlide.className = "swiper-slide js-carousel-video", carouselVideoSlide.innerHTML = `
              <div class="liquid-pdp__gallery-video">
                <video autoplay loop muted playsinline src="${videoUrl}" ></video>
              </div>
            `;
            const slides = Array.from(tempContainer.children);
            slides.splice(video_position, 0, carouselVideoSlide), swiperWrapper.innerHTML = "", slides.forEach(slide => swiperWrapper.appendChild(slide))
          } else swiperWrapper.innerHTML = slidesHtml.join("")
        } else swiperWrapper.innerHTML = slidesHtml.join("");
        swiperWrapper.querySelectorAll("video:not(.js-carousel-video video)").forEach(video => {
          video.playing || video.play().catch(error => {
            console.warn("Video autoplay failed:", error)
          })
        })
      }
      this.init(), this.swiper.params.slidesPerView = currentSlidesPerView, this.swiper.params.loop = !0, this.swiper.update(), this.swiper.slideTo(this.toSwiperSlideIndex(hasVideoAtPosition0 ? 1 : 0), 0), this.zoomGalleryDesktop()
    }
    goToPosition(position) {
      this.swiper && (position === 1 && (position = 0), this.swiper.slideTo(this.toSwiperSlideIndex(position), 0))
    }
  }
  customElements.define("product-gallery", ProductGallery)
}
//# sourceMappingURL=/cdn/shop/t/645/assets/product-gallery.js.map?v=137741686195485508971786645668