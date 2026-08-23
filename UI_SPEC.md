RacunLink UI Specification V1

0. Purpose

This document is the visual source of truth for the RacunLink prototype.

The implementation agent is NOT the UI designer.

Do not reinterpret the visual direction.

Do not replace this design with a generic SaaS template.

Do not change backend behavior while implementing this specification.

The target visual quality is a polished modern consumer SaaS/product website with a strong affiliate-commerce identity.

Primary qualities:

- clean
- spacious but not empty
- modern
- product-focused
- premium
- friendly
- conversion-oriented
- mobile-first
- visually rich without looking busy

The UI must NOT look like:

- a Flask tutorial
- an admin template
- a generic AI-generated SaaS
- a Bootstrap website
- a dashboard theme
- a collection of random cards

---

1. Technology Constraint

Frontend must remain:

- Flask
- Jinja2
- Tailwind CSS CDN
- Vanilla JavaScript

Do not add:

- React
- Vue
- Next.js
- Bootstrap
- npm
- Tailwind compiler
- component frameworks

Use inline Tailwind classes and small amounts of custom CSS where necessary.

---

2. Brand

Brand Name

RacunLink

Primary Color

Purple:

"#7C3AED"

Purple Hover

"#6D28D9"

Purple Dark

"#5B21B6"

Purple Light

"#F5F3FF"

Purple Extra Light

"#FAF8FF"

Main Text

"#111827"

Secondary Text

"#6B7280"

Muted Text

"#9CA3AF"

Border

"#E5E7EB"

Soft Border

"#F1F5F9"

Background

"#FFFFFF"

Alternate Background

"#F8FAFC"

Success

"#10B981"

Warning

"#F59E0B"

Error

"#EF4444"

---

3. Typography

Use a clean modern sans-serif.

Preferred stack:

"Inter, ui-sans-serif, system-ui, sans-serif"

If Inter is unavailable, system sans-serif is acceptable.

Desktop Hero

font-size: "60px"

font-weight: "800"

line-height: "0.98"

letter-spacing: "-0.045em"

Mobile Hero

375–430px:

font-size: "42px"

line-height: "0.98"

font-weight: "800"

letter-spacing: "-0.04em"

On very narrow devices:

"38px"

Section Heading

Desktop:

"40px / 1.05 / 750"

Mobile:

"28–32px / 1.1 / 750"

Card Heading

"16px"

weight:

"600–700"

Body

Desktop:

"16–17px"

Mobile:

"15–16px"

line-height:

"1.6"

Small Text

Minimum normal supporting text:

"13px"

Avoid important copy smaller than 13px.

---

4. Global Layout

Desktop main container:

"max-width: 1180px"

centered.

Horizontal padding:

Desktop:
"32px"

Tablet:
"24px"

Mobile:
"20px"

Never allow content to touch viewport edges.

Section Spacing

Desktop:

"96px"

Mobile:

"64–72px"

Do not create huge empty spaces.

Do not place every section inside a card.

Alternate background surfaces to create rhythm.

---

5. Border Radius

Buttons:

"12px"

Inputs:

"12px"

Normal cards:

"16px"

Large product/interface preview:

"20–24px"

Do not use giant 30–40px radii everywhere.

Do not make everything pill-shaped.

Pills are reserved for:

- collection chips
- small badges
- filters

---

6. Shadows

Use shadows sparingly.

Normal card:

very subtle.

Example concept:

"0 1px 2px rgba(15,23,42,.04)"

Large floating preview:

"0 20px 50px rgba(15,23,42,.08)"

Avoid:

- heavy black shadows
- purple glow everywhere
- neon effects

---

7. HEADER

Desktop height:

"72px"

Mobile:

"60–64px"

White background.

Sticky is allowed.

Use subtle border-bottom.

Desktop

Left:

RacunLink logo.

Right:

"Masuk"

"Mulai Gratis"

Mobile

Same structure.

Logo must remain compact.

Do not make the entire RacunLink word purple.

Use:

small purple brand symbol + dark brand name.

Primary Header Button

Height:

"40px"

Padding:

"0 18px"

Background:

"#7C3AED"

Text:

white

Radius:

"10–12px"

---

8. LANDING HERO

Desktop

Use two-column asymmetric layout.

Grid approximately:

"44% / 56%"

Minimum height should NOT force full viewport height.

Padding top:

approximately "72px"

Padding bottom:

approximately "64px"

LEFT

Headline:

Satu link.
Semua produk
affiliate-mu.

Purple only:

"Semua produk"

Do not gradient the headline.

Maximum text width:

"480px"

Supporting copy:

"Bikin etalase produk, bagikan satu link, dan lihat produk mana yang paling bikin orang klik."

Maximum width:

"440px"

Margin below headline:

"24px"

CTA group:

Primary:

"Buat Etalase Gratis →"

Secondary:

"Lihat Contoh ↓"

Desktop buttons may sit vertically or horizontally depending on available space, but primary must dominate.

Below:

"Gratis • Setup kurang dari 2 menit"

Use subtle muted text.

RIGHT

Show a large RacunLink storefront mockup.

This is the main visual element.

Width:

approximately "400–430px"

Center it inside the right column.

Do not use an oversized phone hardware frame.

Use a clean browser/mobile storefront panel.

Add a subtle shadow.

A few tiny purple decorative elements may float around it, but keep them minimal.

---

9. HERO — MOBILE

Order:

1. headline
2. description
3. primary CTA
4. secondary CTA
5. microcopy
6. storefront preview

Do not put huge whitespace before headline.

Hero begins roughly:

"36–44px"

below header.

Primary CTA:

full width.

Height:

"50px"

Secondary:

full width.

Height:

"48px"

Storefront preview starts roughly:

"36px"

after microcopy.

Preview width:

"100%"

---

10. STOREFRONT MOCKUP

This must look like an actual product.

Do not use generic icons as the primary product visuals.

Header

Avatar.

"Dapur Hemat"

"@dapurhemat"

Bio:

"Barang dapur yang kepake beneran ✨"

Search:

"Cari produk..."

Collection chips:

"Semua"
"Dapur"
"Viral"
"Alat Masak"

Product Grid

2 columns.

Products:

Product 1

Lap Microfiber

Rp19.900

Product 2

Rak Bumbu Mini

Rp32.000

Product 3

Chopper Mini

Rp45.000

Product 4

Botol Minum

Rp29.000

Every product card must have:

- product visual
- product name
- price
- purple CTA

CTA:

"Cek →"

Product Visuals

Prefer actual local product imagery.

If actual images are unavailable, use carefully designed visual placeholders.

Do NOT use:

tiny icon centered in a huge blank box.

Instead:

- pastel surface
- larger product illustration
- enough visual weight to resemble commerce imagery

Suggested product background surfaces:

Microfiber:
very light purple

Rack:
very light warm cream

Chopper:
very light mint

Bottle:
very light blue

---

11. BENEFIT STRIP

Desktop:

one horizontal panel.

3 columns.

Mobile:

one panel with 3 stacked rows.

Benefits:

Cepat dibuat

"Etalase siap dalam beberapa menit."

Icon surface:
light purple.

Semua jadi satu

"Nggak perlu sebar banyak link."

Icon surface:
light mint.

Tahu yang laku

"Lihat produk yang paling sering diklik."

Icon surface:
light amber.

Each row/item:

icon → title + supporting copy.

Do not use giant cards.

---

12. PROBLEM → SOLUTION

Background:

"#F8FAFC"

Heading centered:

Link affiliate masih berantakan?

Desktop:

two panels separated by arrow.

Mobile:

vertical.

BEFORE

Small label:

"Sebelum"

Use subtle red/pink treatment.

Show:

Shopee link

TikTok Shop link

Produk A

Produk B

Produk C

Use intentionally repetitive muted rows.

Do not use real marketplace logos.

TRANSITION

Purple arrow.

Desktop:

→

Mobile:

↓

AFTER

Label:

"Pakai RacunLink"

Green or purple subtle badge.

Show:

"racunlink.id/dapurhemat"

Then small product preview thumbnails/chips.

Supporting statement:

Satu link di bio. Semua rekomendasi produk ada di dalamnya.

---

13. HOW IT WORKS

Background:

white.

Heading:

Mulai jualan lebih rapi dalam 3 langkah

Desktop:

three columns with subtle connecting dotted line.

Mobile:

vertical timeline.

Step 01

Icon:
storefront/store.

Title:

Buat etalase

Description:

"Pilih username dan buat halamanmu."

Step 02

Icon:
tag/product.

Title:

Masukkan produk

Description:

"Tambahkan link affiliate dan kelompokkan produk."

Step 03

Icon:
send/share.

Title:

Bagikan & pantau

Description:

"Taruh RacunLink di bio dan lihat produk yang paling banyak diklik."

Step number:

purple circular badge.

Do not make each step a huge card.

---

14. ANALYTICS SHOWCASE

This is one of the most important sections.

Background:

very subtle purple tint.

Example:

"#FAF8FF"

Desktop layout:

approximately:

"40% text / 60% dashboard"

Mobile:

text first → dashboard.

Text

Headline:

Jangan cuma sebar link.

Second line:

Lihat apa yang benar-benar diklik.

Purple emphasis on second line.

Description:

"RacunLink mencatat kunjungan dan klik, jadi kamu tahu produk mana yang paling menarik perhatian."

Dashboard Preview

Large white card.

Top label:

"CONTOH ANALYTICS"

Metrics row:

Store Views

"1.284"

Product Clicks

"341"

CTR

"26,6%"

Each metric may have a tiny sparkline.

Do not overdo chart details.

Top Products

1. 

Lap Microfiber

142 klik

2. 

Chopper Mini

91 klik

3. 

Rak Bumbu

53 klik

Use horizontal progress bars.

Purple progress.

Muted gray track.

The dashboard must feel like a real interface screenshot, not plain text.

---

15. FINAL CTA

This should be visually memorable.

Use a large purple section.

Background:

"#6D28D9" or "#7C3AED"

White text.

Do NOT require gradient.

Desktop radius:

approximately "24px" if contained.

Mobile may span nearly full width with appropriate margin.

Headline:

Siap bikin etalase affiliate-mu?

Description:

"Buat akun, masukin produk, dan bagikan satu link ke semua calon pembeli."

Button:

white background.

Purple text.

Label:

"Buat Etalase Gratis →"

Below:

"Gratis untuk mulai"

Optional subtle decorative commerce illustrations may be used around the CTA, but they must not distract.

---

16. FOOTER

Minimal.

White background.

Brand:

RacunLink

Links:

Masuk

Daftar

Copyright:

"© 2026 RacunLink"

Desktop can use horizontal layout.

Mobile centered.

---

17. REAL PUBLIC STOREFRONT

The actual "/<username>" page must use the same visual language as the landing preview.

This is extremely important.

The landing preview and real storefront must feel like the same product.

Mobile-first

Recommended content width:

"max-width: 680px"

Desktop should NOT stretch storefront content across the entire monitor.

Center the storefront.

Header

Avatar:
56–64px.

Display name:
18–20px bold.

Username:
13–14px muted/purple.

Bio:
14–15px.

Search

Height:

44–46px.

Light gray background.

Search icon.

No huge border.

Collection Chips

Horizontal scroll.

Selected:

purple background / white text.

Unselected:

light neutral surface / dark text.

Product Cards

Two columns on standard phones.

Gap:

"12px"

Image aspect:

approximately square.

Card border:

subtle.

Radius:

"14–16px"

Product name:

14px semibold.

Price:

14–15px bold.

Old price:

12px muted + line-through.

CTA:

purple.

Height:

36–40px.

Do not make cards unnecessarily tall.

---

18. DASHBOARD VISUAL LANGUAGE

Dashboard is NOT the same layout as storefront.

Dashboard should feel like a productivity tool.

Use:

- neutral background
- white surfaces
- purple actions
- clear metrics
- compact navigation

Do not make dashboard visually playful.

Mobile Dashboard

Top app bar.

Creator/storefront summary.

Metrics in 2-column grid where appropriate.

Navigation should not consume half the screen.

Products should use mobile cards instead of desktop tables.

Desktop

Sidebar allowed.

Sidebar width:

approximately "230–250px".

Main content max width:

"1200px".

---

19. FORMS

Inputs:

height "44–48px"

Radius:

"10–12px"

Border:

"#D1D5DB"

Focus:

purple border/ring.

Labels:

14px semibold.

Helper text:

13px.

Error:

13px red.

Submit button:

minimum height 46px.

Do not use browser-default ugly file inputs without styling.

---

20. INTERACTIONS

Hover:

subtle only.

Buttons may move maximum:

"translateY(-1px)"

No excessive scale animation.

Transitions:

150–200ms.

Focus states must remain visible.

Mobile touch targets:

minimum approximately "44px".

---

21. ICONS

Use one consistent icon style.

Prefer lightweight outline icons.

Do not mix:

emoji
filled icons
outline icons
random SVG styles

Emojis may appear inside creator-generated content/bio but should not be the primary application icon system.

---

22. VISUAL ANTI-PATTERNS

STRICTLY AVOID:

- every section being a card
- gradients everywhere
- purple text everywhere
- giant pills
- huge empty whitespace
- tiny text
- tiny icon in giant box
- generic dashboard templates
- random illustrations
- glassmorphism
- excessive shadows
- excessive border radius
- fake testimonials
- fake statistics presented as real
- fake marketplace logos
- stock photography
- giant hero occupying entire viewport
- centered text for every section
- desktop layout simply scaled down to mobile

---

23. RESPONSIVE TARGETS

Explicitly verify:

Mobile:

"360px"

"375px"

"390px"

"430px"

Tablet:

"768px"

Desktop:

"1280px"

"1440px"

No horizontal overflow.

No clipped text.

No overlapping elements.

No microscopic text.

---

24. PRIORITY

When there is a conflict, prioritize:

1. Mobile usability
2. Public storefront
3. Product visual hierarchy
4. Conversion clarity
5. Readability
6. Desktop polish
7. Decorative details

---

25. IMPLEMENTATION RULE

The implementation agent must treat this specification as authoritative.

Do NOT "improve" the design by introducing a different visual system.

If an exact value is impractical, use the closest sensible Tailwind CDN value.

Preserve all existing Flask functionality.

UI implementation must not break:

- authentication
- onboarding
- product CRUD
- collections
- uploads
- storefront
- click tracking
- analytics

Backend changes are prohibited unless required to fix a UI-breaking bug.

---

26. DEFINITION OF DONE

The UI pass is complete only when:

- landing page follows this visual system
- mobile hero looks intentional
- storefront preview looks like a real product
- actual storefront matches preview language
- products visually resemble commerce items
- analytics looks like a real dashboard
- sections have clear visual rhythm
- mobile typography is readable
- dashboard remains functional
- all existing routes work
- no horizontal overflow exists at target widths
- no backend functionality regresses
