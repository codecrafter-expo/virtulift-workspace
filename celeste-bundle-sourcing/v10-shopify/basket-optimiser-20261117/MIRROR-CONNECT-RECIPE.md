# Mapping the singles mirror by hand: the recipe, and the trap that cost a run

The CSV import maps the four pack products cleanly. The mirror fails it with a
bare `Internal Error`, twice, so it has to go through the connect screen. That
screen is unforgiving in ways worth writing down, because I lost a complete run
of 47 selections to one of them.

## The sequence

1. Open the untracked product and press **Connect**.
2. In *Connecting Your Product*, type **`B0CBS1RSBD`** with real keystrokes and
   press Add. A scripted value write does NOT register on this field - the
   native-setter trick and `execCommand('insertText')` both leave it empty, and
   Add then bounces you back to the untracked list.
3. The mapping screen opens with 48 rows. **21 auto-match correctly**, all Full
   Length. The remaining 27 are the ones created by the size rebuild.
4. Map the 27 from `MIRROR-MANUAL-MAPPING.csv`.
5. Press **Connect** at the bottom right.

## Four things that will catch you

**Never press Escape.** It does not close the dropdown - it leaves the connect
screen entirely and discards every selection made. That is how a finished run of
47 rows was lost. Click empty page space to close a dropdown instead.

**The submit button is disabled until all 48 rows are mapped.** There is no
partial save, so a run cannot be banked and finished later. All 48 in one go.

**Each row's dropdown keeps the list's previous scroll position.** It does not
reset to the top when reopened, so a search that scrolls down from wherever it
was left will run off the end and report "not found" for an option that is
present. Scroll UP first, then search downwards.

**The select has no search.** Typing does nothing - real keystrokes included.
The list is virtualised, ~57 options, and only responds to genuine wheel
events; `scrollTop` writes do not move it, though a dispatched `WheelEvent` does.

## Hot Fudge / XL is special

`Full Length / Large-X-Large / Brown` is not among the options the parent
`B0CBS1RSBD` offers, so that row cannot be filled from the dropdown at all. Use
its **Connect Another Product** button:

- the dialog defaults to **Aliexpress / China** - change Supplier Source to
  **Amazon**, which flips the warehouse to United States on its own
- enter **`B0D97Q17WR`**
- it resolves to *Walifrey Leggings with Pockets for Women* and lists 57
  variants, each with its own **Select**; the one wanted is
  `Fit Type: Full Length | Size: Large X Large | Color: Brown`

Do this row FIRST. Once that product is attached the option exists for the rest
of the run, and the run is not interrupted by a modal halfway through.

## Colour crosswalk, confirmed from the live dropdown

    Black -> Black      Hot Fudge -> Brown      Volcanic Ash -> Grey
    Carbon -> BLUE      Evening Red -> Red      Grass Grey Green -> Green

Carbon is **Blue**, not Navy as the earlier note implied. Every target is
**Full Length**; the listing also carries Capri variants in the same colours and
sizes, and picking one would be invisible until a customer received cropped
leggings.
