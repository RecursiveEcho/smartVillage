---
name: SmartVillages 智慧乡村
description: 现代极简数字旗舰（Apple × Linear 质感）— 村务公开、民生办结、基层台账与 AI 实时核验全栈工作台
colors:
  alabaster-canvas: "#fbfbfd"
  zinc-subtle: "#f4f4f6"
  surface-white: "#ffffff"
  obsidian-focal: "#0b0e14"
  ink-primary: "#0a0b0e"
  ink-secondary: "#525866"
  ink-muted: "#717784"
  precision-cobalt: "#2563eb"
  precision-cobalt-deep: "#1d4ed8"
  emerald-ok: "#059669"
  amber-warn: "#b45309"
  crimson-danger: "#dc2626"
typography:
  display:
    fontFamily: "\"PingFang SC\", \"Hiragino Sans GB\", \"Microsoft YaHei\", \"Noto Sans SC\", -apple-system, BlinkMacSystemFont, \"SF Pro Text\", \"Inter\", system-ui, sans-serif"
    fontSize: "3.25rem"
    fontWeight: 800
    lineHeight: 1.15
    letterSpacing: "-0.035em"
  headline:
    fontFamily: "\"PingFang SC\", \"Hiragino Sans GB\", \"Microsoft YaHei\", \"Noto Sans SC\", -apple-system, BlinkMacSystemFont, \"SF Pro Text\", \"Inter\", system-ui, sans-serif"
    fontSize: "2.125rem"
    fontWeight: 760
    lineHeight: 1.15
    letterSpacing: "-0.03em"
  title:
    fontFamily: "\"PingFang SC\", \"Hiragino Sans GB\", \"Microsoft YaHei\", \"Noto Sans SC\", -apple-system, BlinkMacSystemFont, \"SF Pro Text\", \"Inter\", system-ui, sans-serif"
    fontSize: "1.1875rem"
    fontWeight: 700
    lineHeight: 1.25
    letterSpacing: "-0.02em"
  body:
    fontFamily: "\"PingFang SC\", \"Hiragino Sans GB\", \"Microsoft YaHei\", \"Noto Sans SC\", -apple-system, BlinkMacSystemFont, \"SF Pro Text\", \"Inter\", system-ui, sans-serif"
    fontSize: "0.875rem"
    fontWeight: 400
    lineHeight: 1.65
    letterSpacing: "0em"
  label:
    fontFamily: "\"PingFang SC\", \"Hiragino Sans GB\", \"Microsoft YaHei\", \"Noto Sans SC\", -apple-system, BlinkMacSystemFont, \"SF Pro Text\", \"Inter\", system-ui, sans-serif"
    fontSize: "0.75rem"
    fontWeight: 600
    lineHeight: 1.4
    letterSpacing: "0em"
  mono:
    fontFamily: "\"SFMono-Regular\", ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace"
    fontSize: "0.75rem"
    fontWeight: 600
    lineHeight: 1.5
    letterSpacing: "0em"
rounded:
  bento: "20px"
  panel: "14px"
  control: "10px"
  pill: "9999px"
spacing:
  xs: "6px"
  sm: "10px"
  md: "16px"
  lg: "24px"
  xl: "40px"
components:
  button-primary:
    backgroundColor: "{colors.ink-primary}"
    textColor: "{colors.surface-white}"
    rounded: "{rounded.pill}"
    padding: "0 18px"
    height: "36px"
  button-accent:
    backgroundColor: "{colors.precision-cobalt}"
    textColor: "{colors.surface-white}"
    rounded: "{rounded.pill}"
    padding: "0 18px"
    height: "36px"
  button-secondary:
    backgroundColor: "{colors.surface-white}"
    textColor: "{colors.ink-primary}"
    rounded: "{rounded.control}"
    padding: "0 15px"
    height: "36px"
  input-default:
    backgroundColor: "{colors.surface-white}"
    textColor: "{colors.ink-primary}"
    rounded: "{rounded.control}"
    padding: "0 12px"
    height: "38px"
  bento-tile:
    backgroundColor: "{colors.surface-white}"
    textColor: "{colors.ink-primary}"
    rounded: "{rounded.bento}"
    padding: "26px"
---

# Design System: SmartVillages 智慧乡村

## Overview

**Creative North Star: "The Luminous Civic OS"**

SmartVillages translates grassroots village governance, livelihood ticket workflows, and live AI announcement verification into an Apple × Linear minimalist digital flagship. Instead of stacking uniform bordered cards and heavy modal windows, the interface pairs expansive alabaster breathing room with a Spotlight-style interactive AI command bar, an asymmetric 12-column Bento Control Hub anchored by one deep obsidian focal showcase, and right-hand slide-over inspector drawers for high-frequency operational work.

**Key Characteristics:**
- Luminous alabaster canvas (`#FBFBFD`) with hairline structural separation (`rgba(15, 23, 42, 0.08)`).
- Monumental display typography paired with compact, tabular operational data.
- Single obsidian focal stage (`#0B0E14`) dramatizing live AI-to-Java verification without competing dark chrome across the rest of the workspace.
- Right-hand `SlideDrawer` inspection & editing across Cadre, Admin, and Discussion workflows, replacing stacked blocking modals.

## Colors

The palette relies on crisp light neutrality anchored by near-black ink, precision cobalt for primary links and active focus, and a restrained obsidian anchor for focal system demonstrations.

### Primary
- **Obsidian Flagship Ink** (`#0A0B0E`): Primary display ink, primary pill actions, and active identity marks.
- **Precision Cobalt** (`#2563EB`): Interactive focus rings, inline text links, primary citizen action pills, and active workflow highlights.

### Secondary
- **Obsidian Focal Stage** (`#0B0E14`): Used solely for high-contrast architectural showcase tiles (AI Verification Pipeline and closing conversion banner).

### Neutral
- **Alabaster Canvas** (`#FBFBFD`): Primary page ground across public portal, villager center, and backoffice.
- **Zinc Subtle** (`#F4F4F6`): Secondary rail surfaces, Linear sidebar, segmented control tracks, and recessed panels.
- **Surface White** (`#FFFFFF`): Elevated Bento tiles, data tables, input fields, and slide-over drawers.
- **Slate Secondary** (`#525866`) & **Muted Gray** (`#717784`): Supporting copy, timestamps, and table metadata.

### Named Rules
**The Restrained Signal Rule.** Semantic colors—emerald (`#059669`), amber (`#B45309`), and crimson (`#DC2626`)—appear exclusively inside 6px status dot pills and live system verification indicators, never as decorative surface fills.

## Typography

**Display & Body Font:** `"PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", "Noto Sans SC", -apple-system, BlinkMacSystemFont, "SF Pro Text", "Inter", system-ui, sans-serif`
**Mono Font:** `"SFMono-Regular", ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace`

**Character:** Monumental tight-tracked headlines create immediate clarity in the public portal, while tabular numerals and crisp `13.5px` row typography keep governance ledgers effortless to scan.

### Hierarchy
- **Display** (`800`, `clamp(30px, 4.1vw, 52px)`, `1.15`): Public Home focal statement.
- **Headline** (`760`, `clamp(26px, 3.4vw, 38px)`, `1.15`): Portal & page headers.
- **Title** (`700`, `19px`, `1.25`): Bento tile and drawer headings.
- **Body** (`400`, `14px`, `1.65`): Standard UI copy (`65–75ch` max reading width on articles).
- **Label** (`600`, `12px`, `1.4`): Status pills, table headers, and metadata.

## Layout

Public pages anchor around a centered `1200px` max container with generous vertical rhythm and an asymmetric 12-column Bento grid (`7/5` and `5/7` splits). Operational backoffices (`CadreLayout` and `AdminLayout`) use a persistent `236px` light-zinc sidebar (`64px` collapsed) paired with a `54px` frosted breadcrumb topbar. Mobile viewports (`<= 768px`) collapse Bento columns to single-column stacks and activate a fixed 5-slot bottom dock in the Villager Center.

## Elevation & Depth

Surfaces rely primarily on `1px solid rgba(15, 23, 42, 0.08)` hairline separation and subtle multi-layer ambient shadows rather than heavy boxed outlines.

### Shadow Vocabulary
- **Subtle Resting** (`--shadow-sm: 0 1px 2px rgba(10, 11, 14, 0.04)`): Data tables, secondary buttons, and list panels.
- **Elevated Bento** (`--shadow-md: 0 4px 16px -4px rgba(10, 11, 14, 0.06), 0 1px 2px rgba(10, 11, 14, 0.03)`): Main Bento tiles and floating AI chat composer.
- **Focal / Spotlight** (`--shadow-lg: 0 20px 44px -14px rgba(10, 11, 14, 0.14), 0 2px 6px rgba(10, 11, 14, 0.04)`): Spotlight AI command bar, obsidian tile, and auth card.

## Shapes

Generous geometric rounding scales proportionally with surface size: `20px` on Bento tiles and editorial frames, `14px` on standard panels and article cards, `10px` on inputs and drawer controls, and `9999px` pill geometry on primary CTAs, segmented switches, and status badges.

## Components

### Buttons
- **Shape:** Pill (`9999px`) for primary portal & toolbar CTAs; `10px` radius inside drawers and forms.
- **Primary:** Obsidian ink (`#0A0B0E`) with crisp white text, subtle lift on hover.
- **Accent:** Precision cobalt (`#2563EB`) reserved for key citizen/AI triggers.
- **Secondary / Ghost:** Pure white with hairline border or transparent hover tint.

### Status Pills
- **Style:** Pill container (`9999px`) with translucent semantic background and leading `6px` status dot.

### Slide-Over Drawers
- **Behavior:** Teleported to `body` on the right edge (`440px–600px` wide) with frosted backdrop and exponential ease-out entrance (`cubic-bezier(0.16, 1, 0.3, 1)`), housing full detail inspection, inline accept notes, and create/edit forms.

### Navigation
- **Public & Villager:** `56px` frosted translucent topbar (`backdrop-filter: saturate(180%) blur(18px)`) with centered pill links.
- **Cadre & Admin:** Light-zinc grouped sidebar (`236px`) paired with `lucide-vue-next` `16px` stroke icons and breadcrumb topbar.

## Do's and Don'ts

### Do:
- **Do** pair list/table workflows with right-hand `SlideDrawer` inspectors so users retain list context.
- **Do** use `sv-tabular` / `sv-mono` for IDs, dates, household codes, and API verification metadata.
- **Do** keep headings clean and self-sufficient without decorative eyebrows or kickers above them.

### Don't:
- **Don't** stack identical 4-column icon cards across consecutive sections.
- **Don't** add one-sided colored left borders on rounded boxes or nest cards inside cards.
- **Don't** fabricate quantitative metrics or hide AI service offline states.
