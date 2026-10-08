import '@shopify/ui-extensions/preact';
import {render} from 'preact';

/**
 * Owner-supplied images for checkout (e.g. under Complete Order). Content comes
 * entirely from settings; see shopify.extension.toml.
 */

export default async () => {
  render(<Images />, document.body);
};

const SLOTS = [1, 2, 3];
// Content > Files only - never third-party hosts inside checkout.
const SHOPIFY_CDN = /^https:\/\/cdn\.shopify\.com\//i;

function Images() {
  const settings = shopify.settings.value || {};

  const images = SLOTS.map((n) => ({
    src: String(settings[`image_${n}`] || '').trim(),
    alt: String(settings[`alt_${n}`] || '').trim(),
  })).filter((image) => SHOPIFY_CDN.test(image.src));

  if (!images.length) {
    // Shoppers see nothing until an image is set; the editor gets a hint.
    return shopify.extension.editor ? (
      <s-text color="subdued">Celeste images: paste a Content &gt; Files image link in this block&apos;s settings.</s-text>
    ) : null;
  }

  const sideBySide = String(settings.layout || '').toLowerCase() === 'side by side' && images.length > 1;
  const radius = settings.square_corners ? 'none' : 'base';

  const tiles = images.map((image, i) => (
    <s-image
      key={`image-${i}`}
      src={image.src}
      alt={image.alt}
      accessibilityRole={image.alt ? 'img' : 'presentation'}
      borderRadius={radius}
      inlineSize="fill"
      loading="lazy"
    />
  ));

  const body = sideBySide ? (
    <s-grid gridTemplateColumns={images.map(() => '1fr').join(' ')} gap="small-300" alignItems="center">
      {tiles}
    </s-grid>
  ) : (
    <s-stack gap="small-300">{tiles}</s-stack>
  );

  const maxWidth = Math.round(Number(settings.max_width));
  if (!(maxWidth > 0)) return body;

  return (
    <s-stack alignItems="center">
      <s-box inlineSize="100%" maxInlineSize={`${maxWidth}px`}>
        {body}
      </s-box>
    </s-stack>
  );
}
