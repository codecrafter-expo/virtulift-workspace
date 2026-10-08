# Celeste L'Amour 3:4 Bulk Agent Pack

Place files here:

```text
C:\Users\keita\OneDrive\Desktop\Claude Code\celeste_bulk_image_agent.py
C:\Users\keita\OneDrive\Desktop\Claude Code\config\celeste_image_factory.yml
C:\Users\keita\OneDrive\Desktop\Claude Code\requirements.txt
```

Install:

```powershell
cd "C:\Users\keita\OneDrive\Desktop\Claude Code"
python -m pip install -r requirements.txt
```

Run:

```powershell
python celeste_bulk_image_agent.py --config config\celeste_image_factory.yml --mode preview
python celeste_bulk_image_agent.py --config config\celeste_image_factory.yml --mode prompts
python celeste_bulk_image_agent.py --config config\celeste_image_factory.yml --mode full-production
python celeste_bulk_image_agent.py --config config\celeste_image_factory.yml --mode validate-3x4
```

This starter pack scans all variants, generates prompt files, creates 3:4 individual outputs, and runs dimension/QC reports.

Important: AI pocket removal is not connected in this starter version. The production mode creates 3:4 outputs by preserving the full image and extending the canvas. To make it true AI editing, connect an image-edit API inside the `production()` or `make_3x4()` workflow.
