import '@shopify/ui-extensions/preact';
import {render} from 'preact';
import {useState} from 'preact/hooks';

/**
 * "Text offers" SMS opt-in under Contact - the True Classic layout: pitch,
 * mobile field with an inline "Subscribe*" button, legal disclosure.
 * See shopify.extension.toml for the consent rules this block must keep.
 */

export default async () => {
  render(<TextOffers />, document.body);
};

const DEFAULTS = {
  heading: 'Text offers',
  subheading: 'Get the latest offers and new drops sent straight to your phone ✨',
  field_label: 'Mobile phone (optional)',
  button_label: 'Subscribe*',
  checkbox_label: "You're subscribed to text offers. Uncheck to cancel.",
  disclosure:
    "*By entering your number and clicking Subscribe, you agree to receive recurring automated promotional and personalized marketing text messages (including cart reminders) from Celeste L'Amour at the number provided. Consent is not a condition of purchase. Msg frequency varies. Msg & data rates may apply. Reply HELP for help or STOP to cancel.",
};

/**
 * Loose sanity check only - Shopify formats and validates the number itself
 * (the field has its own country picker). This catches obvious typos without
 * rejecting valid national formats such as UK "07700 900123".
 */
function isPlausiblePhone(raw) {
  const digits = String(raw || '').replace(/\D/g, '');
  return digits.length >= 7 && digits.length <= 15;
}

function TextOffers() {
  const settings = shopify.settings.value || {};
  const copy = (key) => String(settings[key] || '').trim() || DEFAULTS[key];
  const storefront = String(shopify.shop.storefrontUrl || '').replace(/\/$/, '');

  // Only what the buyer has typed. The field itself is uncontrolled: Shopify
  // owns its value and may pre-fill it, so an empty string here is not proof
  // the field is empty.
  const [typed, setTyped] = useState('');
  const [error, setError] = useState('');
  const [subscribed, setSubscribed] = useState(false);

  function handleInput(event) {
    setTyped(String(event.currentTarget.value || ''));
    if (error) setError('');
  }

  function handleChange(event) {
    const value = String(event.currentTarget.value || '').trim();
    setTyped(value);
    setError(value && !isPlausiblePhone(value) ? 'Enter a valid mobile number.' : '');
  }

  // The click is the buyer's affirmative act. It mounts Shopify's consent
  // checkbox already ticked, which is what records SMS marketing consent; the
  // box stays visible so the buyer can see it and untick it.
  function handleSubscribe() {
    const value = typed.trim();
    if (value && !isPlausiblePhone(value)) {
      setError('Enter a valid mobile number.');
      return;
    }
    setError('');
    setSubscribed(true);
  }

  function handleConsentChange(event) {
    setSubscribed(Boolean(event.currentTarget.checked));
  }

  return (
    <s-stack gap="small-200">
      <s-heading>{copy('heading')}</s-heading>
      <s-paragraph>{copy('subheading')}</s-paragraph>
      <s-grid gridTemplateColumns="1fr auto" gap="small-200" alignItems="center">
        <s-consent-phone-field
          label={copy('field_label')}
          policy="sms-marketing"
          type="mobile"
          error={error || undefined}
          onInput={handleInput}
          onChange={handleChange}
        />
        <s-button
          variant="secondary"
          disabled={subscribed}
          accessibilityLabel="Subscribe to text offers"
          onClick={handleSubscribe}
        >
          {subscribed ? 'Subscribed' : copy('button_label')}
        </s-button>
      </s-grid>
      {subscribed ? (
        <s-consent-checkbox
          policy="sms-marketing"
          label={copy('checkbox_label')}
          checked
          onChange={handleConsentChange}
        />
      ) : null}
      <s-paragraph type="small" color="subdued">
        {copy('disclosure')}
        {storefront ? (
          <>
            {' View our '}
            <s-link href={`${storefront}/policies/terms-of-service`} target="_blank">
              Terms of Service
            </s-link>
            {' and '}
            <s-link href={`${storefront}/policies/privacy-policy`} target="_blank">
              Privacy Policy
            </s-link>
            .
          </>
        ) : null}
      </s-paragraph>
    </s-stack>
  );
}
