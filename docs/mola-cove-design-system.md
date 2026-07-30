# Mola Cove — Design System
*"More than just an outfit" — modest fashion boutique, Salé, Morocco*

---

## 0. Brand read

From the profile and grid: warm boutique aesthetic, wood-slat interior, cream/ivory content cards, burgundy floral/stripe motifs, gold script logo, playful French captions, mannequins styled with hijab. Small, personal brand (13 posts, 77 followers) — the tone is intimate, not corporate.

**Design thesis:** the boutique's own logo already contains the whole system — a cream disc, a pink→gold gradient ring, a burgundy line-art silhouette, a gold script wordmark. Everything below is built by pulling those four elements out and applying them consistently, rather than inventing a new "app look" that would compete with the brand instead of extending it.

Avoided on purpose: the generic AI-default cream-+-terracotta-clay combo. Here the warm neutral is paired with **burgundy + gold**, pulled straight from the actual logo and floral prints — a different, brand-true pairing, not a template.

---

## 1. Color palette

| Token                  | Hex       | Source                                        | Usage                                                             |
| ---------------------- | --------- | --------------------------------------------- | ----------------------------------------------------------------- |
| `--cove-cream`         | `#F6EDE1` | Post backgrounds, logo disc                   | Page/app background                                               |
| `--cove-surface`       | `#FFFCF8` | —                                             | Cards, modals, elevated surfaces                                  |
| `--cove-ink`           | `#2A211C` | Warm near-black, not pure black               | Body text, headings                                               |
| `--cove-burgundy`      | `#6E1F2C` | Striped kaftan, floral scarf, script wordmark | Primary brand color — CTAs, active states, price                  |
| `--cove-burgundy-dark` | `#551723` | —                                             | Hover/pressed state for primary                                   |
| `--cove-gold`          | `#C9975A` | Logo ring, buttons on knit, metallic accents  | Secondary accent — dividers, active ring, badges                  |
| `--cove-blush`         | `#EAD2D3` | Blush satin fabric shot                       | Soft surfaces, chip backgrounds, hover fills                      |
| `--cove-cedar`         | `#8B6A4F` | Store wood slats/floor                        | Borders, admin neutrals, icons                                    |
| `--cove-success`       | `#4C7A5E` | —                                             | Muted forest green (not stock bootstrap green — stays in-palette) |
| `--cove-warning`       | `#D9A62E` | Mustard knit top                              | Low stock, pending states                                         |
| `--cove-error`         | `#B23A2E` | —                                             | Warm terracotta-red, distinct from burgundy                       |

**Rule:** cream/ivory does the heavy lifting as background everywhere. Burgundy and gold are accents only — nav, buttons, active states, dividers — never large fill areas. This keeps the product photography (which changes every collection) as the actual color in the room.

WhatsApp green (`#25D366`) is used **only** as a small icon glyph inside the burgundy CTA button — never as a button fill. It signals "this goes to WhatsApp" without turning the UI into a WhatsApp-green app.

---

## 2. Typography

Three roles, used with real restraint — the script face especially should feel rare and special, the way a signature does.

| Role                    | Font                       | Weight          | Where                                                                                                                      |
| ----------------------- | -------------------------- | --------------- | -------------------------------------------------------------------------------------------------------------------------- |
| **Signature / Display** | `Parisienne` (Google Font) | 400             | Logo lockup, one hero accent word, empty states, admin "Bonjour Mola Cove" header. Never body copy.                        |
| **Heading**             | `Cormorant Garamond`       | 500 / 600       | Product names, category titles, prices, section headers — gives the boutique-editorial feel from the "PANTONE" style posts |
| **Body / UI**           | `Jost`                     | 400 / 500 / 600 | Navigation, descriptions, buttons, form labels, admin tables — clean geometric sans, pairs well with the Garamond warmth   |
| **Data (admin only)**   | `IBM Plex Mono`            | 400             | Order refs, timestamps, SKUs — small precision detail in the back office only                                              |

Uppercase nav/labels (like their own highlight labels "NEW ARRIVALS", "VIBES") get slightly widened letter-spacing (`0.04em`) in Jost Medium.

---

## 3. Signature element — the gradient ring

The one bold, memorable move, pulled directly from their existing logo (the pink→gold ring around the disc). Reused in exactly three places so it stays special:

1. **Category navigation** — rendered as horizontally-scrollable circular avatars, exactly like their Instagram highlight circles ("New Arrivals", "Vibes", "Kindness"). Customers already know this pattern from browsing the page itself. The gradient ring appears only around the **active** category.
2. **Featured product frame** — a thin gradient-ring border around the "Nouveauté" (new arrival) hero image on the catalog home.
3. **Loading indicator** — in both the catalog and the admin dashboard, the loading spinner is a rotating arc of this same gradient, not a generic spinner. Small continuity detail between customer app and back office.

Iconography elsewhere stays **thin monoline line-art**, matching the burgundy dress silhouette in the logo — not filled/emoji-style icons.

---

## 4. Layout — customer catalog

```
┌─────────────────────────────────────┐
│  Mola Cove [script logo]      ☰     │  <- cream header, gold hairline divider
├─────────────────────────────────────┤
│  ○ ○ ○ ○ ○  →  scrollable           │  <- circular category avatars,
│ Chemises Kaftans Abayas Foulards    │     gradient ring on active one
├─────────────────────────────────────┤
│  ┌─────────────┐                    │
│  │  FEATURED   │  gradient ring     │  <- hero "new arrival", full-bleed photo
│  │  gold ring  │  frame             │
│  └─────────────┘                    │
├─────────────────────────────────────┤
│  ┌───────┐ ┌───────┐                │
│  │ photo │ │ photo │   masonry,     │  <- product grid: portrait 4:5 cards,
│  │ 4:5   │ │ 4:5   │   not forced   │     masonry rather than cropped grid
│  │ Name  │ │ Name  │   to one ratio │     (matches the varied shot styles
│  │ 320 DH│ │ 450 DH│                │     already in their feed)
│  │[WA CTA│ │[WA CTA│                │
│  └───────┘ └───────┘                │
└─────────────────────────────────────┘
```

- Product card: `--cove-surface` background, `radius-lg` (24px), soft warm shadow (`rgba(42,33,28,.08)`, never pure black shadow).
- Price in Cormorant Garamond 600, burgundy.
- Product name in Jost 500, ink.
- Full-width pill CTA at card bottom: **"Commander sur WhatsApp"**, burgundy fill, small white WhatsApp glyph.
- Category chips (if used instead of/alongside avatars): blush background, burgundy text, gold border when active.

---

## 5. Layout — admin dashboard ("L'Atelier")

Same brand, recalibrated for scanning data quickly. **Light, not dark** — a dark industrial panel would fight the feminine/boutique identity. Think "back office of the shop," not "logistics ops center."

```
┌───────────┬─────────────────────────┐
│  Mola     │  Bonjour, [Owner] ✨     │ <- Parisienne script, only place
│  Cove     │                          │    it appears in admin
│  [script] ├─────────────────────────┤
│           │  [+ Ajouter un produit] │ <- burgundy pill button
│  Produits │                          │
│  Catégories│  ┌─────────────────┐   │
│  Commandes │  │ table: cream/   │   │
│  ─────────│  │ offwhite rows,  │   │
│  ○ ring   │  │ cedar dividers, │   │
│  loading  │  │ burgundy row-   │   │
│           │  │ hover           │   │
└───────────┴─────────────────────────┘
```

- Sidebar: `--cove-cream` background, gold 1px divider from body, burgundy active-item indicator (left bar, not full fill).
- Tables: `--cove-surface` rows alternating with `--cove-cream`, `--cove-cedar` 1px row dividers, `--cove-ink` text, light `--cove-blush` on row hover.
- Primary actions (Save, Add product): filled burgundy pill.
- Secondary/destructive (Delete category): outline in `--cove-error`, fill only on confirm-hover.
- Status badges (In stock / Low stock / Out of stock): `--cove-success` / `--cove-warning` / `--cove-error`, all as soft-tint pills (10% opacity fill, full-opacity text), not solid blocks — keeps the whole dashboard feeling like fabric swatches, not a spreadsheet.

---

## 6. Components quick-reference

| Component        | Spec                                                                                                  |
| ---------------- | ----------------------------------------------------------------------------------------------------- |
| Primary button   | Pill (`radius: 999px`), `--cove-burgundy` fill, `--cove-surface` text, hover → `--cove-burgundy-dark` |
| WhatsApp CTA     | Same as primary + 16px WhatsApp glyph, left-aligned, label "Commander sur WhatsApp"                   |
| Secondary button | `--cove-burgundy` outline (1.5px) on `--cove-surface`, fills on hover                                 |
| Category chip    | Pill, `--cove-blush` fill, `--cove-burgundy` text; active = 1.5px `--cove-gold` border                |
| Product card     | `--cove-surface`, `radius: 24px`, shadow `0 4px 20px rgba(42,33,28,.08)`                              |
| Input field      | `--cove-surface` bg, `--cove-cedar` 1px border, `radius: 12px`, focus ring `--cove-gold`              |
| Divider          | 1px `--cove-gold` at 40% opacity — never a hard grey rule                                             |

---

## 7. Spacing & radius scale

```
Spacing (px): 4  8  12  16  24  32  48  64
Radius:  sm 8px (inputs/chips) · md 16px (buttons) · lg 24px (cards) · pill 999px
```

Generous whitespace around product photography — treat each product like an editorial spread, not a cramped e-commerce tile.

---

## 8. Motion

Quiet and photography-led — this is a fashion brand, not a dashboard SaaS.

- Card entrance: fade + 8px slide-up, 220ms ease-out, staggered ~40ms per card
- Image hover: subtle scale `1.0 → 1.03`, 250ms
- Category ring switch: gradient ring rotates/fades in, 300ms
- Respect `prefers-reduced-motion` — disable stagger/scale, keep instant state changes
- No parallax, no scroll-jacking, no confetti — one signature (the ring), everything else stays disciplined

---

## 9. Voice & microcopy (French-first, matches their own caption tone)

The brand's own captions are warm and a little playful ("My little cousin made this video — you better be nice and like it 😊"). Match that register, not a corporate storefront voice.

- WhatsApp prefilled message: `"Bonjour Mola Cove 🌙 Je suis intéressé(e) par : [Nom produit] – [Prix] DH. Merci !"`
- Empty catalog: `"Les nouveautés arrivent bientôt ✨"`
- Empty orders (admin): `"Aucune commande pour l'instant — partagez votre catalogue !"`
- Low stock badge: `"Il en reste peu"` rather than a bare number
- Errors speak plainly, no apology-filler: `"Le prix doit être un nombre"` not `"Oops! Something went wrong"`

---

## 10. Drop-in tokens

```css
:root {
  --cove-cream: #F6EDE1;
  --cove-surface: #FFFCF8;
  --cove-ink: #2A211C;
  --cove-burgundy: #6E1F2C;
  --cove-burgundy-dark: #551723;
  --cove-gold: #C9975A;
  --cove-blush: #EAD2D3;
  --cove-cedar: #8B6A4F;
  --cove-success: #4C7A5E;
  --cove-warning: #D9A62E;
  --cove-error: #B23A2E;

  --font-display: 'Parisienne', cursive;
  --font-heading: 'Cormorant Garamond', serif;
  --font-body: 'Jost', sans-serif;
  --font-mono: 'IBM Plex Mono', monospace;

  --radius-sm: 8px;
  --radius-md: 16px;
  --radius-lg: 24px;
  --radius-pill: 999px;
}
```

```js
// tailwind.config.js extend block
theme: {
  extend: {
    colors: {
      cream: '#F6EDE1',
      surface: '#FFFCF8',
      ink: '#2A211C',
      burgundy: { DEFAULT: '#6E1F2C', dark: '#551723' },
      gold: '#C9975A',
      blush: '#EAD2D3',
      cedar: '#8B6A4F',
      success: '#4C7A5E',
      warning: '#D9A62E',
      error: '#B23A2E',
    },
    fontFamily: {
      display: ['Parisienne', 'cursive'],
      heading: ['"Cormorant Garamond"', 'serif'],
      body: ['Jost', 'sans-serif'],
      mono: ['"IBM Plex Mono"', 'monospace'],
    },
    borderRadius: { sm: '8px', md: '16px', lg: '24px', pill: '999px' },
  },
},
```
