---
version: "alpha"
name: "Pinterest Warm Discovery"
description: "Pinterest-inspired warm discovery landing page. Ideal for visual marketplaces, inspiration galleries, discovery platforms, visual e-commerce. AI-ready template."
colors:
  primary: "#e60023"
  neutral: "#e5e5e0"
  neutral-2: "#62625b"
  neutral-3: "#91918c"
  surface: "#ffffff"
  on-surface: "#211922"
typography:
  h1:
    fontFamily: system-ui
    fontSize: 2.25rem
    fontWeight: 700
  body-md:
    fontFamily: system-ui
    fontSize: 1rem
    fontWeight: 400
  label-caps:
    fontFamily: system-ui
    fontSize: 0.75rem
    fontWeight: 500
rounded:
  sm: 16px
  md: 32px
  lg: 48px
components:
  button-primary:
    backgroundColor: "{colors.primary}"
    textColor: "{colors.surface}"
    rounded: "{rounded.sm}"
    padding: 12px
---

## Overview
Pinterest-inspired warm discovery system adapted for AI Pulse Hub's curated tools, free trials, and deal pins. Light/warm discovery is the primary mode.

## Monetization & Compliance Rules
- No pop-ups or blocking modals.
- At most 1 `in_feed` ad slot per 8 deal cards.
- Every affiliate card or sponsored pin displays a `Partner` or `Sponsored` label (no UI emojis).
- All outbound affiliate/sponsor links use `target="_blank" rel="noopener sponsored"`.
- Empty `ads.json` slots fall back to the Sunday newsletter signup block.
