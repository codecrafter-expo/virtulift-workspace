# Six-color gallery

Local preview: http://127.0.0.1:8773/ . No Shopify changes.

Eight full-length views for Black, Grey, Brown, Red, Army Green and Heather Grey. Source poses come from the existing Celeste gallery; five colors use image-generation edits guided by supplier photos. These are edited previews, not verified supplier product photography. Existing garment construction and marketing callouts are retained and are not newly substantiated by this work.

41 unique PNG assets provide 48 selectable views. Black has eight original views. Grey, Brown, Red and Army Green have seven edits each; their rear detail uses a CSS zoom of the matching back image. Heather Grey has five edits: waistband uses a zoom of front, shape/support uses walking, rear uses a zoom of back. Those seven slots substitute framing because image generation was blocked; Heather Grey's two substituted slots do not reproduce the original callout artwork.

Capri retains its actual supplier photo rather than displaying full-length imagery. Offers, supplier sizes, ASIN mappings and availability constraints are unchanged.

Generation provenance: gallery-jobs.json and gallery-completed.json. Assets are local under assets/gallery; raster assets are excluded from Git by repository policy. Run qa_gallery.py and qa.py against the local server.
