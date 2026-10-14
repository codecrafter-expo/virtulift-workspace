  // Each color owns its full gallery; size/free-pair changes keep the current slide.
  var galleryColor = null;
  var galleryIndex = 0;
  function paintGallery(c) {
    if (!el.track || galleryColor === c.name) return;
    var imgs = c.images && c.images.length ? c.images : (c.image ? [c.image] : []);
    if (!imgs.length) return;
    var dots = root.querySelector('.sb-gal__dots');
    var tabs = root.querySelector('.sb-gal__tabs');
    var fragment = document.createDocumentFragment();
    dots.replaceChildren();
    tabs.replaceChildren();
    imgs.forEach(function (src, i) {
      var label = c.labels && c.labels[i] || 'Product photo ' + (i + 1);
      var slide = document.createElement('div');
      slide.className = 'sb-gal__slide';
      slide.setAttribute('role', 'group');
      slide.setAttribute('aria-label', (i + 1) + ' of ' + imgs.length);
      var picture = document.createElement('picture');
      var mobile = document.createElement('source');
      mobile.media = '(max-width: 989px)';
      mobile.setAttribute('data-sb-mobile-source', '');
      mobile.srcset = c.mobileImages && c.mobileImages[i] || src;
      var img = document.createElement('img');
      img.src = src;
      img.alt = CFG.productTitle + ' - ' + c.name + ' - ' + label;
      img.width = 1164;
      img.height = 1351;
      img.setAttribute('data-sb-gallery-index', i);
      if (i === 0) {
        img.setAttribute('data-sb-hero-img', '');
        img.fetchPriority = 'high';
      } else img.loading = 'lazy';
      picture.append(mobile, img);
      slide.append(picture);
      fragment.append(slide);
      var dot = document.createElement('button');
      dot.type = 'button';
      dot.className = 'sb-gal__dot';
      dot.setAttribute('data-sb-dot', i);
      dot.setAttribute('aria-label', label + ', photo ' + (i + 1) + ' of ' + imgs.length);
      dot.addEventListener('click', function () { slideTo(i); });
      dots.append(dot);
      var tab = document.createElement('button');
      tab.type = 'button';
      tab.className = 'sb-gal__tab';
      tab.setAttribute('data-sb-tab', i);
      tab.setAttribute('aria-label', label + ', photo ' + (i + 1) + ' of ' + imgs.length);
      tab.addEventListener('click', function () { slideTo(i); });
      var thumb = document.createElement('img');
      thumb.src = px(src, 160);
      thumb.alt = '';
      thumb.width = 64;
      thumb.height = 74;
      thumb.loading = 'lazy';
      tab.append(thumb);
      tabs.append(tab);
    });
    el.track.replaceChildren(fragment);
    el.heroImg = el.track.querySelector('[data-sb-hero-img]');
    el.dots = dots.querySelectorAll('[data-sb-dot]');
    el.tabs = tabs.querySelectorAll('[data-sb-tab]');
    galleryColor = c.name;
    galleryIndex = 0;
    clearTimeout(tick);
    el.track.scrollTo({ left: 0, behavior: 'instant' });
    mark(0);
  }

