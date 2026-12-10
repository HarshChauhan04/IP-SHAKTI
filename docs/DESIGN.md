# DESIGN.md: IP-SHAKTI

## Principle
Structured, high-contrast editorial layout on Home, Classify, Library, and About. **Calm on Ask.** This is a legal-citation tool: readability and speed come first.

## Tokens (`static/css/tokens.css`)
| Token | Value | Use |
|---|---|---|
| `--ink` | `#0A0A0A` | Dark hero, pull-down menu, footer, high-contrast blocks |
| `--paper` | `#FFFFFF` | Primary light reading surfaces (Ask body, Library, Classify, Evaluate, About) |
| `--surface-subtle` | `#F5F6F5` | Secondary light panels and table headers |
| `--text-main` | `#111111` | Primary text on white surfaces |
| `--text-muted` | `#525252` | Muted metadata text on white surfaces |
| `--border-light` | `#E2E5E2` | 1px borders on light surfaces |
| `--accent-green` | `#16A34A` | Primary buttons, active states, focus rings, accents |
| `--accent-green-dark` | `#15803D` | Accessible green text/labels on white surfaces |
| `--accent-bright` | `#22C55E` | Green highlights on dark (`--ink`) surfaces |

- **Contrast rules:** White text on black or green; black text on white. Never use green as a full-page background.
- **Anti-slop rules:** No purple gradients, glassmorphism (`backdrop-filter`), emoji icons, heavy drop shadows, or lorem ipsum.

## Typography
- Display: Bricolage Grotesque
- Body: Plus Jakarta Sans (17px, line-height 1.6)
- Mono: JetBrains Mono (citations, section refs, badges)

## Performance & Interactions
- **No heavy animations or delays:** No Three.js, Lenis, GSAP, or lime wipe-out page overlays. All transitions are GPU-composited (`<= 180ms`) or instant under `prefers-reduced-motion`.
- **Pull-Down Menu:** Full-screen `#0A0A0A` panel drops from top with keyboard support (Home, Ask, Classify, Library, Evaluate, About).
- **Kinetic Ribbon Hero:** Pure CSS marquee ribbon on `#0A0A0A` hero.
- **Directional Marquee:** Throttled scroll-direction marquee on Home.
- **Horizontal Scroll:** Horizontal RAG pipeline steps on Home and Law Timeline on Library.
- **Category Slider:** Range slider + keyboard tabs + clarifying questions on Classify.
- **Hover Reveal:** Hover/focus statute rows on Library to reveal excerpts and effective dates.
- **Citation Pop-Up:** Click any `[n]` chip or sidebar citation on Ask to inspect the full chunk, page, section, and source link.
- **Team Section:** Vertical cards (`static/images/anvesha.jpg`, `static/images/harsh.jpg`) with Image -> Name -> Role.

## JS Rules
One file per feature in `static/js/`, each under ~150 lines, no inline `onclick` handlers, no global leaks.
