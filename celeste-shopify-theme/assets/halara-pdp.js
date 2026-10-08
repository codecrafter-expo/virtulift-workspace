(function() {
  function initPDPSection(config) {
    var sectionId = config.sectionId;    var showSavingsBadge = !!config.showSavingsBadge;    var savingsBadgeTextTemplate = config.savingsBadgeTextTemplate || 'SAVE [percent]%';

    // Load variant data
    var variantJsonEl = document.getElementById('ProductJson-' + sectionId);
    var optionsJsonEl = document.getElementById('ProductOptionsJson-' + sectionId);
    if (!variantJsonEl || !optionsJsonEl) return;

    var variants = JSON.parse(variantJsonEl.textContent);
    var optionNames = JSON.parse(optionsJsonEl.textContent);

    // Track currently selected options
    var selectedOptions = {};
    // Initialize from currently active selectors
    document.querySelectorAll('.shopdev-halara-legging-product-page-new .pdp-option-selector[data-section-id="' + sectionId + '"].active').forEach(function(el) {
      var pos = el.getAttribute('data-option-position');
      selectedOptions[pos] = el.getAttribute('data-option-value');
    });

    // Option selector click handler
    var optionSelectors = document.querySelectorAll('.shopdev-halara-legging-product-page-new .pdp-option-selector[data-section-id="' + sectionId + '"]');
    optionSelectors.forEach(function(selector) {
      selector.addEventListener('click', function() {
        var position = this.getAttribute('data-option-position');
        var value = this.getAttribute('data-option-value');

        // Update active state within same option group
        document.querySelectorAll('.shopdev-halara-legging-product-page-new .pdp-option-selector[data-section-id="' + sectionId + '"][data-option-position="' + position + '"]').forEach(function(s) {
          s.classList.remove('active');
        });
        this.classList.add('active');

        // Update selected options
        selectedOptions[position] = value;

        // Update color label if this is a color option
        var optionIndex = parseInt(position) - 1;
        var optionNameLower = (optionNames[optionIndex] || '').toLowerCase();
        if (optionNameLower === 'color' || optionNameLower === 'colour') {
          var colorLabel = document.getElementById('pdp-color-label-' + sectionId);
          if (colorLabel) colorLabel.textContent = value;
        }
        if (optionNameLower === 'length') {
          var lengthLabel = document.getElementById('pdp-length-label-' + sectionId);
          if (lengthLabel) lengthLabel.textContent = value;
        }

        // Find matching variant
        var matchedVariant = findVariant();
        if (matchedVariant) {
          updateVariant(matchedVariant);
        }
      });
    });

    function findVariant() {
      for (var i = 0; i < variants.length; i++) {
        var variant = variants[i];
        var match = true;
        for (var pos in selectedOptions) {
          var idx = parseInt(pos) - 1;
          if (variant.options && variant.options[idx] !== selectedOptions[pos]) {
            match = false;
            break;
          }
        }
        if (match) return variant;
      }
      return null;
    }

    function normalizeMediaValue(value) {
      return String(value || '').toLowerCase().replace(/[^a-z0-9]+/g, ' ').trim();
    }

    function getSelectedColorValue() {
      for (var i = 0; i < optionNames.length; i++) {
        var optionName = String(optionNames[i] || '').toLowerCase();
        if (optionName === 'color' || optionName === 'colour' || optionName.indexOf('color') !== -1 || optionName.indexOf('colour') !== -1) {
          return selectedOptions[String(i + 1)] || '';
        }
      }
      return '';
    }

    function getVariantMediaId(variant) {
      if (!variant) return '';
      if (variant.featured_media && variant.featured_media.id) return String(variant.featured_media.id);
      if (variant.featured_image && variant.featured_image.id) return String(variant.featured_image.id);
      return '';
    }

    function uniqueMediaItems(items) {
      var seen = {};
      var unique = [];
      items.forEach(function(item) {
        var id = item.getAttribute('data-media-id') || unique.length;
        if (!seen[id]) {
          seen[id] = true;
          unique.push(item);
        }
      });
      return unique;
    }

    function updateProductMedia(variant) {
      var grid = document.getElementById('pdp-media-grid-' + sectionId);
      if (!grid) return;

      var maxVisible = parseInt(grid.getAttribute('data-max-visible-media'), 10) || 6;
      var mediaItems = Array.prototype.slice.call(grid.querySelectorAll('.pdp-media-item[data-section-id="' + sectionId + '"]'));
      if (!mediaItems.length) return;

      var selectedColor = normalizeMediaValue(getSelectedColorValue());
      var variantMediaId = getVariantMediaId(variant);
      var matchedItems = [];

      // Preferred method: put the color name in each image alt text, e.g. "Black", "Black front", "Black back".
      if (selectedColor) {
        matchedItems = mediaItems.filter(function(item) {
          var alt = normalizeMediaValue(item.getAttribute('data-media-alt'));
          return alt && alt.indexOf(selectedColor) !== -1;
        });
      }

      // Fallback: if variant images are configured in Shopify, start from the selected variant image.
      if (!matchedItems.length && variantMediaId) {
        var startIndex = mediaItems.findIndex(function(item) {
          return String(item.getAttribute('data-media-id')) === variantMediaId;
        });
        if (startIndex > -1) {
          matchedItems = mediaItems.slice(startIndex, startIndex + maxVisible);
        }
      }

      // Final fallback: show the first product images.
      if (!matchedItems.length) {
        matchedItems = mediaItems;
      }

      // Keep selected variant image first when it exists in the matched color group.
      if (variantMediaId) {
        var featured = matchedItems.filter(function(item) {
          return String(item.getAttribute('data-media-id')) === variantMediaId;
        });
        var rest = matchedItems.filter(function(item) {
          return String(item.getAttribute('data-media-id')) !== variantMediaId;
        });
        matchedItems = featured.concat(rest);
      }

      // If a color group has fewer than 6 images, fill remaining slots with general product media.
      matchedItems = uniqueMediaItems(matchedItems.concat(mediaItems)).slice(0, maxVisible);

      mediaItems.forEach(function(item) {
        item.classList.remove('is-visible');
      });

      matchedItems.forEach(function(item) {
        item.classList.add('is-visible');
      });

      // Keep mobile thumbnail strip aligned with currently visible media.
      var thumbsWrap = document.getElementById('pdp-mobile-media-thumbs-' + sectionId);
      if (thumbsWrap) {
        var matchedIds = matchedItems.map(function(item) { return String(item.getAttribute('data-media-id')); });
        var firstVisibleThumb = null;
        thumbsWrap.querySelectorAll('.pdp-mobile-media-thumb[data-section-id="' + sectionId + '"]').forEach(function(thumb) {
          var isVisible = matchedIds.indexOf(String(thumb.getAttribute('data-media-id'))) > -1;
          thumb.classList.toggle('is-visible', isVisible);
          thumb.classList.remove('active');
          if (isVisible && !firstVisibleThumb) firstVisibleThumb = thumb;
        });
        if (firstVisibleThumb) firstVisibleThumb.classList.add('active');
      }
    }

    function updateVariant(variant) {
      // Update every hidden variant ID input inside this section.
      var sectionEl = document.querySelector('.pp-section-' + sectionId);
      if (sectionEl) {
        sectionEl.querySelectorAll('input[name="id"][type="hidden"]').forEach(function(input) {
          input.value = variant.id;
        });
      }

      // Update product media based on selected color/variant.
      updateProductMedia(variant);

      // Update every price display in this section, including mobile summary + desktop summary.
      var priceHtml = '';
      if (variant.compare_at_price && variant.compare_at_price > variant.price) {
        priceHtml = '<span class="pdp-price-current is-sale">' + formatMoney(variant.price) + '</span>';
        priceHtml += '<span class="pdp-price-compare">' + formatMoney(variant.compare_at_price) + '</span>';
        if (showSavingsBadge) {
          var savingsPercent = Math.round(((variant.compare_at_price - variant.price) / variant.compare_at_price) * 100);
          var savingsLabel = savingsBadgeTextTemplate.replace('[percent]', savingsPercent);
          priceHtml += '<span class="pdp-price-saving-badge">' + savingsLabel + '</span>';
        }
      } else {
        priceHtml = '<span class="pdp-price-current">' + formatMoney(variant.price) + '</span>';
      }
      var sectionRoot = document.querySelector('.pp-section-' + sectionId);
      if (sectionRoot) {
        sectionRoot.querySelectorAll('.pdp-price-display').forEach(function(priceDisplay) {
          priceDisplay.innerHTML = priceHtml;
        });
      }

      // Update add to bag button
      var addBtn = document.getElementById('pdp-add-to-bag-' + sectionId);
      if (addBtn) {
        if (variant.available) {
          addBtn.disabled = false;
          addBtn.classList.remove('opacity-50', 'cursor-not-allowed');
          addBtn.textContent = (config.atcText || '+ ADD TO BAG');
        } else {
          addBtn.disabled = true;
          addBtn.classList.add('opacity-50', 'cursor-not-allowed');
          addBtn.textContent = (config.soldOutText || 'SOLD OUT');
        }
      }

      // Update URL with variant parameter
      var url = new URL(window.location.href);
      url.searchParams.set('variant', variant.id);
      window.history.replaceState({}, '', url.toString());
    }

    function formatMoney(cents) {
      if (typeof cents === 'string') cents = parseInt(cents);
      var amount = (cents / 100).toFixed(2);
      return '$' + amount;
    }

    // PP Variant picker (select-based) handler
    var ppSelects = document.querySelectorAll('.shopdev-halara-legging-product-page-new .pp-variant-option-select[data-section-id="' + sectionId + '"]');
    ppSelects.forEach(function(sel) {
      sel.addEventListener('change', function() {
        var position = this.getAttribute('data-option-position');
        var value = this.value;
        selectedOptions[position] = value;
        // Also update the main option selectors if they exist
        document.querySelectorAll('.shopdev-halara-legging-product-page-new .pdp-option-selector[data-section-id="' + sectionId + '"][data-option-position="' + position + '"]').forEach(function(s) {
          s.classList.remove('active');
          if (s.getAttribute('data-option-value') === value) {
            s.classList.add('active');
          }
        });
        var matchedVariant = findVariant();
        if (matchedVariant) {
          updateVariant(matchedVariant);
        }
      });
    });

    // Enforce max product media count and initial color-based media group.
    updateProductMedia(findVariant());

    // Mobile product media thumbnail controls.
    var mobileThumbsWrap = document.getElementById('pdp-mobile-media-thumbs-' + sectionId);
    var mobileMediaGrid = document.getElementById('pdp-media-grid-' + sectionId);
    if (mobileThumbsWrap && mobileMediaGrid) {
      mobileThumbsWrap.querySelectorAll('.pdp-mobile-media-thumb[data-section-id="' + sectionId + '"]').forEach(function(thumb) {
        thumb.addEventListener('click', function() {
          var mediaId = this.getAttribute('data-media-id');
          var target = mobileMediaGrid.querySelector('.pdp-media-item[data-media-id="' + mediaId + '"]');
          if (target) {
            mobileMediaGrid.scrollTo({ left: target.offsetLeft - mobileMediaGrid.offsetLeft, behavior: 'smooth' });
          }
          mobileThumbsWrap.querySelectorAll('.pdp-mobile-media-thumb').forEach(function(t) { t.classList.remove('active'); });
          this.classList.add('active');
        });
      });

      var thumbScrollTimer;
      mobileMediaGrid.addEventListener('scroll', function() {
        window.clearTimeout(thumbScrollTimer);
        thumbScrollTimer = window.setTimeout(function() {
          var visibleItems = Array.prototype.slice.call(mobileMediaGrid.querySelectorAll('.pdp-media-item.is-visible'));
          if (!visibleItems.length) return;
          var closest = visibleItems[0];
          var closestDistance = Math.abs(mobileMediaGrid.scrollLeft - closest.offsetLeft);
          visibleItems.forEach(function(item) {
            var distance = Math.abs(mobileMediaGrid.scrollLeft - item.offsetLeft);
            if (distance < closestDistance) {
              closest = item;
              closestDistance = distance;
            }
          });
          var activeMediaId = closest.getAttribute('data-media-id');
          mobileThumbsWrap.querySelectorAll('.pdp-mobile-media-thumb').forEach(function(t) {
            t.classList.toggle('active', String(t.getAttribute('data-media-id')) === String(activeMediaId));
          });
        }, 80);
      });
    }


    // Built-in Size Chart modal controls.
    var sizeChartModal = document.getElementById('pdp-size-chart-modal-' + sectionId);
    if (sizeChartModal) {
      var sizeChartDrawer = sizeChartModal.querySelector('.pdp-size-chart-drawer');

      function openSizeChartModal(event) {
        if (event) event.preventDefault();
        sizeChartModal.classList.add('is-open');
        sizeChartModal.setAttribute('aria-hidden', 'false');
        document.documentElement.style.overflow = 'hidden';
        document.body.style.overflow = 'hidden';
        if (sizeChartDrawer) sizeChartDrawer.focus();
      }

      function closeSizeChartModal() {
        sizeChartModal.classList.remove('is-open');
        sizeChartModal.setAttribute('aria-hidden', 'true');
        document.documentElement.style.overflow = '';
        document.body.style.overflow = '';
      }

      document.querySelectorAll('.shopdev-halara-legging-product-page-new .pdp-size-chart-link[data-size-chart-open="' + sectionId + '"]').forEach(function(trigger) {
        trigger.addEventListener('click', openSizeChartModal);
      });

      sizeChartModal.querySelectorAll('[data-size-chart-close]').forEach(function(closeBtn) {
        closeBtn.addEventListener('click', closeSizeChartModal);
      });

      document.addEventListener('keydown', function(event) {
        if (event.key === 'Escape' && sizeChartModal.classList.contains('is-open')) {
          closeSizeChartModal();
        }
      });

      sizeChartModal.querySelectorAll('.pdp-size-chart-unit-btn').forEach(function(unitBtn) {
        unitBtn.addEventListener('click', function() {
          var unit = this.getAttribute('data-size-chart-unit') || 'in';
          sizeChartModal.querySelectorAll('.pdp-size-chart-unit-btn').forEach(function(btn) {
            var isActive = btn.getAttribute('data-size-chart-unit') === unit;
            btn.classList.toggle('active', isActive);
            btn.setAttribute('aria-pressed', isActive ? 'true' : 'false');
          });
          sizeChartModal.querySelectorAll('[data-unit-cell]').forEach(function(cell) {
            var value = cell.getAttribute(unit === 'cm' ? 'data-cm' : 'data-in');
            if (value) cell.textContent = value;
          });
          sizeChartModal.querySelectorAll('[data-unit-label]').forEach(function(label) {
            var value = label.getAttribute(unit === 'cm' ? 'data-cm-label' : 'data-in-label');
            if (value) label.textContent = value;
          });
        });
      });

      sizeChartModal.querySelectorAll('.pdp-size-chart-length-btn').forEach(function(lengthBtn) {
        lengthBtn.addEventListener('click', function() {
          var group = this.closest('.pdp-size-chart-length-toggle');
          if (!group) return;
          group.querySelectorAll('.pdp-size-chart-length-btn').forEach(function(btn) {
            btn.classList.remove('active');
            btn.setAttribute('aria-pressed', 'false');
          });
          this.classList.add('active');
          this.setAttribute('aria-pressed', 'true');
        });
      });
    }

    // Sticky ATC visibility
    var stickyAtc = document.getElementById('pp-sticky-atc-' + sectionId);
    var addToBagBtn = document.getElementById('pdp-add-to-bag-' + sectionId);
    if (stickyAtc && addToBagBtn) {
      var stickyObserver = new IntersectionObserver(function(entries) {
        entries.forEach(function(entry) {
          if (entry.isIntersecting) {
            stickyAtc.classList.remove('visible');
          } else {
            stickyAtc.classList.add('visible');
          }
        });
      }, { threshold: 0 });
      stickyObserver.observe(addToBagBtn);
    }

    // Offerings carousel functionality
    function initOfferingsCarousel(blockId) {
      var cards = document.querySelectorAll('.pp-offering-card[data-offerings-id="' + blockId + '"]');
      var dots = document.querySelectorAll('.pp-offerings-dot[data-offerings-id="' + blockId + '"]');
      var descEl = document.getElementById('pp-offering-desc-' + blockId);
      var dataEl = document.getElementById('pp-offerings-data-' + blockId);
      if (!cards.length || !descEl || !dataEl) return;

      var descriptions = [];
      try { descriptions = JSON.parse(dataEl.textContent); } catch(e) {}
      var currentIndex = 0;

      function escapeHtml(value) {
        return String(value || '').replace(/[&<>"']/g, function(char) {
          return ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#039;' })[char];
        });
      }

      function setActive(index) {
        if (index < 0) index = cards.length - 1;
        if (index >= cards.length) index = 0;
        currentIndex = index;
        cards.forEach(function(c) { c.classList.remove('active'); });
        dots.forEach(function(d) { d.classList.remove('active'); });
        cards[index].classList.add('active');
        if (dots[index]) dots[index].classList.add('active');
        var activeOffering = descriptions[index] || {};
        if (typeof activeOffering === 'string') {
          descEl.textContent = activeOffering;
        } else {
          var title = activeOffering.title || '';
          var text = activeOffering.text || '';
          descEl.innerHTML = '<div class="pdp-offering-desc-title">' + escapeHtml(title) + '</div><div class="pdp-offering-desc-subtitle">' + escapeHtml(text) + '</div>';
        }
      }

      cards.forEach(function(card) {
        card.addEventListener('click', function() {
          var idx = parseInt(this.getAttribute('data-offering-index'), 10);
          setActive(idx);
        });
      });

      dots.forEach(function(dot) {
        dot.addEventListener('click', function() {
          var idx = parseInt(this.getAttribute('data-offering-dot'), 10);
          setActive(idx);
        });
      });

      var navBtns = document.querySelectorAll('.pp-offerings-nav-btn[data-offerings-id="' + blockId + '"]');
      navBtns.forEach(function(btn) {
        btn.addEventListener('click', function() {
          var dir = this.getAttribute('data-dir');
          if (dir === 'prev') {
            setActive(currentIndex - 1);
          } else {
            setActive(currentIndex + 1);
          }
        });
      });
    }

    // Initialize all offerings carousels on the page
    document.querySelectorAll('.pp-offerings-carousel').forEach(function(carousel) {
      var firstCard = carousel.querySelector('.pp-offering-card');
      if (firstCard) {
        var blockId = firstCard.getAttribute('data-offerings-id');
        if (blockId) initOfferingsCarousel(blockId);
      }
    });


    // Cross-sell tabs + horizontal scroll arrows.
    function initProductCrossSell(crossSellRoot) {
      if (!crossSellRoot) return;
      var crossId = crossSellRoot.getAttribute('data-cross-sell-section');
      var tabs = crossSellRoot.querySelectorAll('.pdp-cross-sell-tab[data-cross-sell-target="' + crossId + '"]');
      var panes = crossSellRoot.querySelectorAll('.pdp-cross-sell-pane[data-cross-sell-target="' + crossId + '"]');
      var viewLinks = crossSellRoot.querySelectorAll('.pdp-cross-sell-view-link[data-cross-sell-target="' + crossId + '"]');

      tabs.forEach(function(tab) {
        tab.addEventListener('click', function() {
          var idx = this.getAttribute('data-cross-sell-tab');
          tabs.forEach(function(t) { t.classList.remove('is-active'); t.setAttribute('aria-selected', 'false'); });
          this.classList.add('is-active');
          this.setAttribute('aria-selected', 'true');
          panes.forEach(function(pane) { pane.classList.toggle('is-active', pane.getAttribute('data-cross-sell-pane') === idx); });
          viewLinks.forEach(function(link) { link.classList.toggle('is-active', link.getAttribute('data-cross-sell-view-link') === idx); });
        });
      });

      crossSellRoot.querySelectorAll('.pdp-cross-sell-arrow[data-cross-sell-target="' + crossId + '"]').forEach(function(btn) {
        btn.addEventListener('click', function() {
          var activePane = crossSellRoot.querySelector('.pdp-cross-sell-pane.is-active');
          if (!activePane) return;
          var scroller = activePane.querySelector('.pdp-cross-sell-scroller');
          if (!scroller) return;
          var dir = this.getAttribute('data-cross-sell-scroll') === 'prev' ? -1 : 1;
          var distance = Math.max(240, Math.floor(scroller.clientWidth * 0.78));
          scroller.scrollBy({ left: dir * distance, behavior: 'smooth' });
        });
      });
    }
    document.querySelectorAll('.shopdev-halara-legging-product-page-new .pdp-cross-sell-section').forEach(initProductCrossSell);

    // Visitors counter random update
    var visitorsCounters = document.querySelectorAll('.shopdev-halara-legging-product-page-new .pp-visitors-counter');
    visitorsCounters.forEach(function(counter) {
      var textEl = counter.querySelector('span:last-child');
      if (textEl) {
        setInterval(function() {
          var text = textEl.textContent;
          var match = text.match(/^(\d+)/);
          if (match) {
            var base = parseInt(match[1]);
            var variation = Math.floor(Math.random() * 5) - 2;
            var newVal = Math.max(1, base + variation);
            textEl.textContent = text.replace(/^\d+/, newVal);
          }
        }, 5000);
      }
    });
  }

  function initAllPDPSections() {
    document.querySelectorAll('script[data-pdp-section-config]').forEach(function(el) {
      var sectionId = el.getAttribute('data-section-id');
      if (!sectionId || el.getAttribute('data-initialized') === 'true') return;
      try {
        var config = JSON.parse(el.textContent || '{}');
        config.sectionId = config.sectionId || sectionId;
        initPDPSection(config);
        el.setAttribute('data-initialized', 'true');
      } catch (error) {
        console.warn('PDP section config failed to initialize', error);
      }
    });
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initAllPDPSections);
  } else {
    initAllPDPSections();
  }

  document.addEventListener('shopify:section:load', function() {
    document.querySelectorAll('script[data-pdp-section-config]').forEach(function(el) { el.removeAttribute('data-initialized'); });
    initAllPDPSections();
  });
})();
