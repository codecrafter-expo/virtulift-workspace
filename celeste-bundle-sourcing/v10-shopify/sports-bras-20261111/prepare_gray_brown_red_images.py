from pathlib import Path
import json,shutil
base=Path(__file__).resolve().parent
out=base/'images/individual'
out.mkdir(parents=True,exist_ok=True)
pose=Path(r'C:/Users/keita/AppData/Local/Temp/codex-clipboard-d2f5b67a-0f35-41f4-9e3a-d702947fbb05.png')
shutil.copy2(pose,out/'grey.png')
common='Use case: identity-preserve. Edit target is Image 1, the single model photograph. Image 2 is ONLY a supplier fabric-colour reference, not a layout or pose reference. Produce exactly ONE continuous portrait photograph, no grid, collage, panels or extra subjects. Preserve the exact model identity, partial face crop, body shape, arms and hands, pose, her right hand stretching the shoulder strap, white studio background, pants, lighting, ribbed fabric texture, neckline, stitching, seams, bra length, straps and all garment geometry of Image 1. Change ONLY the bra fabric colour, including all visible bra straps and trim. Keep the camera framing and 679:849 portrait aspect ratio the same. No text, no labels, no logos, no props. '
entries=[
 {'color':'Grey','slug':'grey','mode':'source-copy','output':str(out/'grey.png'),'reference':str(pose),'note':'The supplied pose photo already matches supplier Grey, so reused unchanged.'},
 {'color':'Light Grey','slug':'light-grey','target':str(pose),'reference':str(base/'images/references/light-grey-brown-supplier.jpg'),'prompt':common+'Match the Light Grey bra at the LOWER LEFT of Image 2: light cool silver grey with subtle heathered ribbing. It must clearly be light grey, not white and not dark charcoal. Do not borrow any garment shape or layout from Image 2.'},
 {'color':'Brown','slug':'brown','target':str(pose),'reference':str(base/'images/references/light-grey-brown-supplier.jpg'),'prompt':common+'Match the Brown bra at the LOWER RIGHT of Image 2: warm dark chocolate brown. Match the supplier hue and depth faithfully under the original photo lighting. Do not borrow any garment shape or layout from Image 2.'},
 {'color':'Red','slug':'red','target':str(pose),'reference':str(base/'images/references/red-supplier.jpg'),'prompt':common+'Match the Red bra at the TOP of Image 2: saturated bright true scarlet red, not maroon, plum or pink. Match the supplier hue faithfully under the original photo lighting. Do not borrow any garment shape or layout from Image 2.'}
]
(out/'grey-brown-red-prompts.json').write_text(json.dumps(entries,indent=2)+'\n',encoding='utf-8')
print('Saved Grey original and exact prompt manifest.')
