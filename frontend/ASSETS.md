# Asset origins

The three event WebP assets in `public/assets/` are cropped from the user-supplied visual reference `C:/Users/LOQ/Downloads/NAI-MINDCLASH.png` (1199 × 1312). No new brand identity or trophy illustration was generated.

| Asset | Source rectangle (left, top, right, bottom) |
| --- | --- |
| `najah-ai-society.webp` | 82, 35, 314, 139 |
| `mindclash-wordmark.webp` | 30, 220, 330, 377 |
| `mindclash-trophy.webp` | 0, 530, 330, 915 |

`inter-latin.woff2` is the Latin variable Inter webfont downloaded from Google Fonts, with its SIL Open Font License included as `public/assets/OFL.txt`. UI icons are from lucide-react (ISC license). `favicon.svg` is a simple authored event monogram.

The society logo uses CSS contrast followed by screen blending to neutralize the navy source backdrop and eliminate its visible rectangular frame. The original brand asset remains intact; keyboard focus on the logo link remains visible.


## New cinematic hero

`public/assets/mindclash-brain-hero.webp` was generated using the built-in image_gen tool, with `8f2ca69e-923e-4a25-9225-39870cde903b.png` supplied only as a style reference. The generated illustration was converted to WebP at quality 93 (1122 x 1402, approximately 280 KiB). Its exact generation prompt and provenance are preserved in the adjacent JSON file. The image contains no UI, text, or logo; the page renders its own identity and form controls.


## Official transparent logo

`nai-logo-transparent.png` removes the white background and empty margins from the user-supplied `Screenshot 2026-10-04 213322.png`, using the built-in image_gen tool. Actual RGBA transparency is verified. Its exact edit prompt is in the adjacent JSON. The original `nai-logo.png` remains intact. Header CSS brightens the displayed purple/blue logo for readability on navy; no frame, background or blending is used.


## Event wordmark typography

`barlow-condensed-800-italic.woff2` and `barlow-condensed-900-italic.woff2` are locally hosted Google Fonts Barlow Condensed display fonts. Their SIL Open Font License is `Barlow-OFL.txt`. Used only for the event wordmark; form typography remains Inter.
