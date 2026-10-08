"""Stage 2 copywriter. Uses Claude if ANTHROPIC_API_KEY is set; otherwise falls back
to the email's seed_copy so the pipeline renders end-to-end offline."""
import os, json

SYSTEM = (
 "You write email copy for Celeste L'Amour (shapewear, bodysuits, waist trainers & activewear, "
 "XS-3X). Voice: balanced premium-feminine, confident, warm. Territories: sculpted confidence / "
 "comfort that contours / premium fit for real bodies. Oswald headlines are SHORT and uppercase. "
 "Never invent discounts; respect the "
 "offer state given. Return JSON ONLY matching the requested keys."
)

def copy_for(email: dict, flow: dict) -> dict:
    seed = dict(email.get("seed_copy") or {})
    key = os.environ.get("ANTHROPIC_API_KEY")
    if not key:
        return seed  # offline / deterministic build
    try:
        import anthropic
        client = anthropic.Anthropic(api_key=key)
        prompt = {
            "intent": email["intent"], "offer": email["offer"],
            "modules": email["modules"], "subject_seed": email["subject_variants"][0],
            "preview_seed": email["preview"], "brief": email["copy_brief"],
            "product": "Celeste Sculpt Scrunch Leggings $39.99, 4.7 stars",
            "return_keys": ["headline","eyebrow","subcopy","cta_label","subject_final",
                            "preview_final","by_module"],
        }
        msg = client.messages.create(
            model="claude-sonnet-4-20250514", max_tokens=1200, system=SYSTEM,
            messages=[{"role":"user","content":json.dumps(prompt)}])
        text = "".join(b.text for b in msg.content if b.type == "text")
        out = json.loads(text.replace("```json","").replace("```","").strip())
        seed.update({k:v for k,v in out.items() if v})       # Claude overrides seed
        return seed
    except Exception as e:
        print(f"[claude] fallback to seed_copy ({e})")
        return seed
