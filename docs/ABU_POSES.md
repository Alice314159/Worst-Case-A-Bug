# Abu pose images

**Status 2026-12-18:** scenes come from the author's expression set, cropped left of the
lettering into `scene-*.webp` and shown unframed with a soft fade (`.wc-pose`):
coding → Build, reading → Books & writing, hiking → Life hero, debugging → Field Notes
(My Bugs), smile → Now; `abu-bug.webp` (circle) → 404. Still missing: Think (late-night
data research) and Podcast (recording with headphones).

Make these in the same style as `assets/brand/abu/abu-portrait.webp` and the
Yosemite banner, then drop them into `assets/brand/abu/` with these exact names
and run `python3 scripts/site_navigation.py`. Each page shows its pose only when
the file exists; 404 shows `abu-bug.webp` over its drawing when present.

Format: square, 1200 × 1200, WebP, under 200 KB, warm paper background
(about #F5F0E6), subject centred (pages crop it into a circle).

Shared description to start every prompt with (attach `abu-portrait.webp` as the
reference image):

> Loose watercolor and ink illustration on warm cream paper, same character as
> the reference: an East Asian woman with black, shoulder-length, wavy,
> wind-blown hair with a centre part, thin round gold-rimmed glasses, warm wide
> smile, light-blue hooded jacket under a dark navy shell. Soft blue and sage
> palette, a single small orange cartoon bug with a dashed flight path as the
> only orange accent. Square composition, subject centred, plenty of paper
> around the edges, no text.

| File | Used on | Add to the prompt |
| --- | --- | --- |
| `abu-coding.webp` | Build (products.html) | Sitting at a wooden desk with a laptop, a mug and sticky notes, typing and smiling at the screen; the little bug sits on the laptop lid. |
| `abu-exploring.webp` | Life (journal.html) | Walking on a mountain trail with a dark backpack and a water bottle, granite cliffs and pines behind; the bug flies ahead. |
| `abu-reading.webp` | Books & writing (writing.html) | Sitting cross-legged reading an English paperback, a pencil behind the ear, small notes in the margins; the bug peeks over the page. |
| `abu-thinking.webp` | Think (quant.html), small | Looking at a simple hand-drawn line chart on paper, chin on hand, thoughtful smile; keep it calm, the bug barely visible. |
| `abu-bug.webp` | 404 page | Kneeling and peering through a big magnifying glass at the little orange bug on the ground, playful surprised expression. |

Rights: record each new file in CREDITS.md as author-supplied artwork.
