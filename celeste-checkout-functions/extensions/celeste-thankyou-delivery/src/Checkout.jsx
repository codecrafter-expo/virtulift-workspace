import '@shopify/ui-extensions/preact';
import {render} from 'preact';

/**
 * Thank-you page "What happens next" steps. Content comes entirely from
 * settings; see shopify.extension.toml for why and for the claims rule.
 */

export default async () => {
  render(<NextSteps />, document.body);
};

/** Splits "Title | detail" into its two halves; tolerates a missing pipe. */
function splitPair(raw) {
  const value = String(raw || '').trim();
  if (!value) return null;
  const idx = value.indexOf('|');
  if (idx === -1) return {head: value, tail: ''};
  return {head: value.slice(0, idx).trim(), tail: value.slice(idx + 1).trim()};
}

/** Icon follows the step's own title so steps can be rewritten freely. */
function iconFor(title) {
  const t = title.toLowerCase();
  if (/question|help|contact/.test(t)) return 'question-circle';
  if (/track/.test(t)) return 'location';
  if (/deliver|arriv/.test(t)) return 'delivered';
  if (/ship|dispatch|on its way/.test(t)) return 'delivery';
  if (/pack|process|prepar|confirm/.test(t)) return 'order';
  return 'check-circle';
}

function NextSteps() {
  const settings = shopify.settings.value || {};
  const steps = [settings.step_1, settings.step_2, settings.step_3]
    .map(splitPair)
    .filter((pair) => pair && pair.head);
  // Nothing configured: render nothing rather than an unchecked promise.
  if (!steps.length) return null;

  const heading = String(settings.heading || '').trim() || 'What happens next';
  const helpText = String(settings.help_text || '').trim();
  const linkLabel = String(settings.help_link_label || '').trim();
  const linkUrl = String(settings.help_link_url || '').trim();
  const hasLink = Boolean(linkLabel && /^(https:\/\/|mailto:)/.test(linkUrl));

  return (
    <s-box border="base" borderRadius="large" padding="base">
      <s-stack gap="base">
        <s-heading>{heading}</s-heading>
        <s-stack gap="base">
          {steps.map((step, i) => (
            <s-grid key={`s${i}`} gridTemplateColumns="auto 1fr" gap="small-200" alignItems="start">
              <s-icon type={iconFor(step.head)} tone="success" />
              <s-stack gap="none">
                <s-text type="strong">{`${i + 1}. ${step.head}`}</s-text>
                {step.tail ? <s-text color="subdued">{step.tail}</s-text> : null}
              </s-stack>
            </s-grid>
          ))}
        </s-stack>
        {helpText || hasLink ? (
          <s-stack direction="inline" gap="small-200" alignItems="center">
            <s-icon type="email" tone="success" size="small" />
            <s-text>
              {helpText}
              {hasLink ? (
                <>
                  {helpText ? ' ' : ''}
                  <s-link href={linkUrl} target="_blank">
                    {linkLabel}
                  </s-link>
                </>
              ) : null}
            </s-text>
          </s-stack>
        ) : null}
      </s-stack>
    </s-box>
  );
}
