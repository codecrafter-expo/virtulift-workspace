import os, typer
from pipeline import generate, render_qa, push_templates, assemble_flow, manifest
app = typer.Typer(help="Celeste L'Amour × Klaviyo email pipeline")

@app.command()
def build(flow: str = typer.Option(..., '--flow'),
          push: bool = typer.Option(True, help="push templates to Klaviyo"),
          create_flow: bool = typer.Option(False, help="headless beta flow create (Draft)"),
          set_live: bool = typer.Option(False, help="flip flow to live (approval gate)")):
    spec = generate.load_spec(f"flows/{flow}.yaml")
    generate.assert_offer_doctrine(spec)
    os.makedirs("build", exist_ok=True)
    for email in spec["emails"]:
        copy = generate.copy(email, spec["flow"])
        html = render_qa.render(email, copy)
        rep = render_qa.qa(html, email)
        path = f"build/{flow}_{email['id']}.html"
        open(path, "w", encoding="utf-8").write(html)
        if not rep.ok:
            raise SystemExit(f"[QA FAIL] {email['id']}: {rep.errors}")
        print(f"[ok] {email['id']} -> {path}")
        if push and os.environ.get("KLAVIYO_API_KEY"):
            tid = push_templates.upsert(flow, spec["flow"]["name"], email, html)
            print(f"     pushed template {tid}")
    if create_flow and os.environ.get("KLAVIYO_API_KEY"):
        fid = assemble_flow.assemble(spec, set_live=set_live)
        print(f"[flow] {flow} -> {fid} ({'live' if set_live else 'draft'})")

@app.command()
def golive(flow: str = typer.Option(..., '--flow')):
    fid = manifest.load().get("flows", {}).get(flow)
    if not fid: raise SystemExit(f"no flow id for {flow}; run build --create-flow first")
    assemble_flow.set_status(fid, "live")
    print(f"[live] {flow} -> {fid}")

if __name__ == "__main__":
    app()
