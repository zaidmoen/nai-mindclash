---
name: NAI MINDCLASH
description: Cinematic violet university competition registration.
colors:
  page-bg: "#0b0b19"
  text: "#f5f2ff"
  muted: "#bdb8d2"
  purple: "#ca98ff"
  error: "#ffafb9"
  focus-ring: "#ddb6ff"
  panel-border: "#9364cb"
  section-border: "#6c468e8c"
  field-border: "#77608d"
  field-text: "#f4ecff"
  field-placeholder: "#bfb2d0"
typography:
  headline:
    fontFamily: "Inter, Segoe UI, sans-serif"
    fontSize: "clamp(1.6rem, 2.3vw, 2.25rem)"
    fontWeight: 750
    lineHeight: 1.2
  title:
    fontFamily: "Inter, Segoe UI, sans-serif"
    fontSize: "1.17rem"
    fontWeight: 650
    lineHeight: 1.25
  label:
    fontFamily: "Inter, Segoe UI, sans-serif"
    fontSize: ".875rem"
    fontWeight: 550
    lineHeight: 1.4
  field:
    fontFamily: "Inter, Segoe UI, sans-serif"
    fontSize: ".875rem"
    fontWeight: 400
rounded:
  panel: "23px"
  section: "14px"
  field: "7px"
spacing:
  section-gap: "13px"
  field-column-gap: "24px"
components:
  button-primary:
    textColor: "#fff"
    rounded: "{rounded.section}"
    padding: "13px 20px"
    height: "58px"
---

# NAI MINDCLASH design system

## Overview

The user-supplied reference establishes the visual direction: cinematic violet and blue light, a dimensional brain illustration, and a large registration panel. The page remains an operational form with real labels, error handling and a pending registration receipt.

## Colors

Navy forms the ground. Lavender text, violet borders, luminous purple accents and blue highlights reproduce the reference's visual language. Pink marks required fields and errors. The metallic wordmark uses a white-to-lavender-to-blue gradient explicitly drawn from the supplied image.

## Typography

The event wordmark uses locally hosted Barlow Condensed italic (800 for NAI, 900 for MINDCLASH). Size follows its own column using container units. The tagline is upright Inter, with individual words kept together and Conquer given slightly stronger weight. A muted silver/lavender/blue fill and restrained orbital light preserve the reference identity.

Use locally hosted variable Inter for the interface. Headings are compact and bold; labels stay readable. The event wordmark uses heavy italic lettering; mobile inputs use 16px text to avoid focus zoom.

## Layout

At desktop sizes the page uses a .63fr/1fr grid with a 32px gap and 24px page padding, up to 1600px wide. The left brand rail is sticky, with logo, event wordmark, introduction, generated illustration and three features. The right panel contains a heading, full-width four-step navigation and four form sections. Member rows use four fields at wide widths, two columns below 1350px, and one column below 540px. Below 760px the page becomes one column and the illustration is a quiet atmospheric layer in the compact brand header.

## Elevation & Depth

Use subtle inset highlights on purple panels. The primary action carries a luminous violet gradient and soft offset shadow. The generated hero supplies actual dimensional artwork; do not replace it with geometric placeholders. Keep glow concentrated around the art, active step and submit action.

## Shapes

The main panel has 23px corners, sections 14px, inputs 7px and member rows 11px. Step nodes are circular. Small section statuses use pill shapes.

## Components

- Progress navigation: four buttons with numbered nodes, current and filled states, accessible names and keyboard focus. Each focuses the destination section's first control.
- Form sections: icon tile, heading, subtitle and right-aligned status. The final action lives inside confirmation.
- Fields: dark translucent fill, lavender border and visible focus treatment. Preserve associated inline errors and international phone support.
- Member rows: violet identity badge and aligned fields. Preserve WhatsApp instead of replacing it with the reference's academic year column.
- Primary action: 58px minimum height, rocket icon, violet gradient, loading and disabled states. Show success only after API confirmation.
- Privacy: native labelled modal dialog. Success: pending receipt with copy reference action.

## Do's and Don'ts

Preserve the user reference's composition, genuine NAI brand, generated artwork and working API behavior. Keep the latest main's complete and provisional roster options. Do not invent event dates, venue, awards or acceptance claims. Do not persist student details in browser storage. Browser preview is unavailable; rendered fidelity and contrast have not been verified directly.


## Organizer dashboard surface

The native Django staff surface at `/manage/` inherits the navy, violet, transparent NAI logo and generated brain artwork. It retains Arabic and RTL content with a fixed left brand sidebar, four metric cards and a two-column chart/table/activity layout. Cairo covers Arabic; Inter covers Latin and tabular numerals. At 1100px the content panels stack and metrics become two columns. At 760px the sidebar becomes a horizontal navigation header. Tables retain horizontal scrolling for operational records rather than hiding fields. Empty charts show real zero states. Changes to payment and team status still require the original Django permissions, CSRF-protected POST forms and confirmations.
