---
name: NAI MINDCLASH
description: Navy and violet glass for Najah AI Society team registration.
colors:
  text: "#f5f2ff"
  muted: "#bdb8d2"
  purple: "#ca98ff"
  line: "#514566"
  error: "#ffafb9"
  page-bg: "#0b0b19"
  white: "#fff"
  focus-ring: "#ddb6ff"
  panel-border: "#88709e"
  section-border: "#5b496e"
  section-border-active: "#ab83cf"
  field-border: "#71627f"
  field-border-hover: "#b49ecb"
  field-border-focus: "#c592ff"
  field-focus-bg: "#26203b"
  field-text: "#f5efff"
  field-placeholder: "#b8b1c8"
  label: "#f1ecfb"
  required: "#fc8da8"
  secondary-bg: "#69408a40"
  secondary-bg-hover: "#74449e80"
  secondary-text: "#f2e5ff"
  progress-track: "#393151"
  progress-filled: "#d1a2ff"
  dialog-bg: "#1a1529"
  dialog-text: "#e8def5"
typography:
  display:
    fontFamily: "Inter, 'Segoe UI', sans-serif"
    fontSize: "clamp(1.8rem, 3.5vw, 3rem)"
    fontWeight: 700
    lineHeight: 1.3
    letterSpacing: "-.035em"
  headline:
    fontFamily: "Inter, 'Segoe UI', sans-serif"
    fontSize: "clamp(1.5rem, 2.2vw, 2rem)"
    fontWeight: 700
    lineHeight: 1.18
    letterSpacing: "-.035em"
  title:
    fontFamily: "Inter, 'Segoe UI', sans-serif"
    fontSize: "1.25rem"
    fontWeight: 650
    lineHeight: 1.3
    letterSpacing: "-.023em"
  body:
    fontFamily: "Inter, 'Segoe UI', sans-serif"
    fontSize: ".92rem"
    fontWeight: 400
    lineHeight: 1.8
  label:
    fontFamily: "Inter, 'Segoe UI', sans-serif"
    fontSize: ".875rem"
    fontWeight: 600
    lineHeight: 1.5
  field:
    fontFamily: "Inter, 'Segoe UI', sans-serif"
    fontSize: ".9375rem"
    fontWeight: 400
    lineHeight: "normal"
  action:
    fontFamily: "Inter, 'Segoe UI', sans-serif"
    fontSize: "1.09rem"
    fontWeight: 650
    letterSpacing: "-.015em"
rounded:
  checkbox: "4px"
  control: "8px"
  row: "10px"
  section-mobile: "12px"
  action: "13px"
  section: "14px"
  panel-compact: "17px"
  dialog: "18px"
  panel-mobile: "20px"
  panel: "26px"
spacing:
  tight: "7px"
  icon: "8px"
  field: "10px"
  inline: "12px"
  grid: "14px"
  section: "16px"
  heading: "18px"
  inset: "20px"
  wide: "24px"
  column: "27px"
components:
  button-primary:
    textColor: "{colors.white}"
    typography: "{typography.action}"
    rounded: "{rounded.action}"
    padding: "13px 24px"
    width: "100%"
  button-secondary:
    backgroundColor: "{colors.secondary-bg}"
    textColor: "{colors.secondary-text}"
    typography: "{typography.field}"
    rounded: "{rounded.control}"
    padding: "10px 16px"
  button-secondary-hover:
    backgroundColor: "{colors.secondary-bg-hover}"
  input:
    textColor: "{colors.field-text}"
    typography: "{typography.field}"
    rounded: "{rounded.control}"
    padding: "0 10px 0 37px"
    height: "38px"
    width: "100%"
  section-card:
    textColor: "{colors.text}"
    rounded: "{rounded.section}"
    padding: "17px 20px 19px"
  progress-segment:
    backgroundColor: "{colors.progress-track}"
    rounded: "{rounded.control}"
    height: "5px"
  progress-segment-filled:
    backgroundColor: "{colors.progress-filled}"
---

# Design System: NAI MINDCLASH

## Overview

**Creative North Star: "Navy and Violet Glass"**

The user's supplied NAI-MINDCLASH.png is the visual authority: dark navy grounds, luminous violet frames, lavender line icons, the Najah AI Society identity, and a crystalline brain trophy. Inter gives the compact English form a consistent type system. Rounded translucent surfaces separate the form from the ambient orbital artwork.

This document captures `frontend/src/styles.css` and `frontend/src/App.tsx`; the tokens describe the implementation. Browser visual QA was unavailable, so rendered contrast, desktop/mobile appearance, and fidelity to the reference have not been verified.

**Key Characteristics:**
- Navy backgrounds with layered violet gradients and fine lavender borders.
- A numbered four-section timeline and compact, labeled form controls.
- Supplied society and event imagery; restrained line icons for form meaning.
- Responsive compression followed by a single-column mobile form.

## Colors

The palette places pale lavender text and violet emphasis over near-black navy. Frontmatter is the normative primitive palette; multi-stop gradients remain in the source and sidecar snippets.

### Primary

- **Violet** (`purple`): the root accent token. Action gradients, active section markers, and filled progress segments use related source shades.
- **Lavender focus** (`focus-ring`, `field-border-focus`): keyboard outlines and the focused field frame.

### Neutral

- **Navy ground** (`page-bg`): the root background beneath the page's radial and linear layers.
- **Pale lavender** (`text`, `field-text`, `label`): main text, entered values, and field labels; `muted` is the existing root muted token.
- **Violet gray** (`line`, `panel-border`, `section-border`, `field-border`): fine divisions and increasingly prominent container edges.
- **Dialog navy** (`dialog-bg`, `dialog-text`): the opaque privacy surface and its text.

Error copy uses `error`; required marks use `required`. Error fields also change their border and expose linked error text. Secondary actions and the four-segment indicator have dedicated surface/state tokens.

**The State Pairing Rule.** Keep the visible error message with the error border; keep section numbers or completion checks alongside color changes.

## Typography

Use locally hosted variable Inter, with Segoe UI and sans-serif fallbacks. The source loads weights (100–900); headings use dense spacing and semibold weights, while longer supporting copy uses a more open line height. Raster identity wordmarks remain imagery.

- **Display:** the receipt heading; the source inherits the browser's bold heading weight. It becomes (2rem) at the mobile breakpoint.
- **Headline:** the registration title. At widths at most (760px), use (1.45rem); at most (480px), use (1.32rem).
- **Title:** section headings. They reduce through (1.08rem), (1.03rem), and (1rem) at the corresponding layout breakpoints.
- **Body:** sidebar descriptive copy; header support copy starts at (.87rem), and section descriptions at (.79rem). These are separate observed roles, not a uniform body-size scale.
- **Label / field:** desktop form labels and values remain compact. Member values begin at (.65rem), increase to (.74rem) at most (980px), and all participant inputs/selects reach (1rem) at most (480px).

## Layout

The desktop shell is centered at a maximum width (1392px), with a branded rail (276px), a flexible registration panel, a column gap (42px), and outer padding (46px 40px 0). The panel leaves extra left inset for timeline markers. Sections use a gap (16px); leader fields use two equal columns with gaps (14px 27px). Member rows pair a badge with four compact fields.

| Source condition | Existing behavior |
| --- | --- |
| At least 1450px | Shell top inset becomes 56px; panel/section top spacing and timeline gaps increase. |
| At most 1190px | Rail becomes 226px, shell gap 25px, shell padding 30px 25px 0; member badges stack their icon and label. |
| At most 980px | Rail becomes 204px; progress moves beneath the heading; member fields use two columns; team information uses one column. |
| At most 760px | Shell becomes a block capped at 620px with 18px side insets. A compact two-part brand header replaces the rail. Trophy, descriptive sidebar copy, features, and sidebar footer are hidden. Team information returns to two columns; leader/member fields remain two columns. |
| At most 480px | Shell side insets become 12px. Team, leader, and member fields stack; member badges sit above fields. Primary controls are at least 44px high, with 43px inner inputs; member inner inputs are 41px. |

The document body has a minimum width (320px). The privacy dialog is capped at (520px), leaves (36px) total viewport clearance, and has a maximum height (85dvh).

## Elevation & Depth

Depth combines translucent gradients, thin borders, inset highlights, ambient orbital artwork, and diffuse outer shadows. The registration panel adds backdrop blur (18px); the privacy backdrop uses blur (7px). These effects follow the supplied glass reference.

- **Panel:** inset upper/lower highlights with a broad shadow beneath the main surface.
- **Section:** a small inset highlight and low outer shadow; active emphasis primarily changes the border and numbered marker.
- **Action:** inset light plus a violet outer glow; hover brightens the button and lifts it (2px).
- **Dialog:** the strongest dark outer shadow over a dimmed backdrop.

Exact shadows and motion values are recorded in `.impeccable/design.json`. The panel enters over (1s); ordinary state transitions range from (.18s) to (.35s). Reduced-motion styles shorten animations and transitions to (.01ms), limit animation iteration to one, and disable smooth scrolling.

## Shapes

Large glass surfaces have the broadest corners; nested sections and member rows tighten progressively. Inputs and secondary buttons share the control radius; the primary action has its own larger radius. Numbered timeline markers are circular. Panel corners reduce at the mobile and compact breakpoints. Borders are generally (1px), with stronger numbered-marker and checkbox strokes.

## Components

- **Primary button:** full-width violet gradient, white text, a send/loading icon, and a right arrow; minimum height (52px). Hover adds brightness, lift, and glow; active returns to the resting position; disabled opacity is (.6). The form disables while submitting.
- **Secondary and text buttons:** translucent violet bordered actions for receipt copy/dialog acknowledgement; quieter unfilled text actions underline on hover. Keyboard focus uses an offset outline (2px, offset 4px).
- **Fields:** icon-leading translucent controls with visible labels. Hover lightens the border; focus-within changes the border/background and adds a faint ring. Selects use an inline chevron. Errors add a border and linked message; required markers remain visible.
- **Section cards:** four numbered cards share a vertical timeline. Focus within a section updates the header indicator and active marker; completion replaces a number with a check. This is one continuous form, rather than separate wizard screens.
- **Roster:** a fixed four-person indicator, one leader, and three additional member rows. Member badges identify members 2–4. Keep this relationship when extending the form.
- **Confirmations:** custom square checkboxes use a visible check when selected, with the full label as the click target.
- **Progress:** four short rounded segments accompany “Step … of 4.” Filled segments follow the active section; they are informational, not navigation controls.
- **Privacy / receipt:** the native modal dialog has a linked heading and named close button. The receipt replaces the form, receives focus, offers a selectable/copyable reference, and explicitly describes pending review.

## Do's and Don'ts

### Do:
- **Do** preserve the supplied Najah AI Society identity, event wordmark, and crystal trophy.
- **Do** retain the navy ground, violet glass layering, lavender borders, and line-icon vocabulary.
- **Do** keep visible labels, linked error text, keyboard focus treatments, and reduced-motion behavior.
- **Do** follow the existing responsive field sizes and breakpoint behavior when adding form content.

### Don't:
- **Don't** turn the informational progress segments or locked roster size into selectable controls.
- **Don't** use color as the only indication of validation or section completion.
- **Don't** present the pending receipt as competition acceptance.
- **Don't** claim rendered contrast or reference fidelity has been verified without browser visual QA.


### Registration refinement ? November 29, 2026

The form now uses 46px controls, 14px labels, and member inputs of at least 16px. Member details use a consistent two-column grid with open dividers between teammates; below 540px all fields stack. The sidebar remains sticky on desktop and becomes a compact header below 760px. Section navigation is keyboard accessible, with a 36px target over each progress segment, a current-section name, and filled-state indicators. Timeline connectors follow section height when text wraps. Existing navy/violet identity, source artwork, API integration, and the four-person roster are preserved.

Browser preview remains unavailable; this refinement has build and source verification, not a rendered visual approval.
