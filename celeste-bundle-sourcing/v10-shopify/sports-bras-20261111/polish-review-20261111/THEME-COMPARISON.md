# Fresh live-versus-draft comparison

Observed 2026-11-12T04:34:57.333Z. Draft **147176914995** is UNPUBLISHED; live **146022301747** is MAIN. Both complete inventories were retrieved. There are 620 draft files, 618 live files and seven differences. Every one of the 618 live-file hashes is unchanged between the before/after inventories.

| Key | Draft MD5 | Live MD5 | Action |
|---|---|---|---|
| assets/sb-cart.css | 2aa68261c924c510557fd9b605157cda | 12dafbbd968132b3efb593918fb0fccb | Reviewed target; merge scoped changes after fresh backup and QA |
| assets/sb-cart.js | b4d2ec44755b39bc7d04d60a3d1ec02c | b3abcc89824e595f9da5eac1dc1adc58 | Reviewed target; merge scoped changes after fresh backup and QA |
| assets/theme.js | a1f09a52190ef8e2658a9ed6d7054100 | 04145f7c13539dad9ccc7f79a2939c9c | Reviewed target; merge scoped changes after fresh backup and QA |
| sections/clx-square-pdp-v10.liquid | 0e5fcbdac45ecaa092779ddb25ce23d6 | a4760fe2a8fa53faeb4dd8a7fc1097fa | Reviewed target; merge scoped changes after fresh backup and QA |
| sections/sb-cart.liquid | 8794f41395190861593643ad2f703792 | 8d59d255da768156f246d3584c87a244 | Reviewed target; merge scoped changes after fresh backup and QA |
| snippets/sb-bra-pack-config.liquid | 35f9e79160fef75daacc2646fb46d938 | Absent | Reviewed target; merge scoped changes after fresh backup and QA |
| snippets/sb-tank-trio-config.liquid | 7e4d5037e5ea52984f3dda56907b5203 | Absent | Exclude obsolete tank-trio configuration |

The six reviewed after/ outputs match the draft hashes above. Do not copy the whole theme or publish the draft. The seventh file is not needed by the reviewed cart, which disables the former tank-trio feature and renders the sports-bra configuration. This statement covers the reviewed cart dependency; do not infer an exhaustive dependency audit of every theme file.

Before any later live installation, discover the current MAIN theme, fetch fresh source files and compare them again. If the live asset has changed, merge only the reviewed patch. For assets/theme.js, append/update only the marked last-product tracker. For the V10 section, merge the main-benefit block and separate under-ATC assurance changes; preserve schema, hero gallery and all other content.
