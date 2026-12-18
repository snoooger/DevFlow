# Visual engineering: building the scenes of a visual-led page

Contents: [Pick the technique from the visual](#pick-the-technique-from-the-visual) · [The default kit](#the-default-kit) · [Stack](#stack) · [Scroll scenes](#scroll-scenes) · [Canvas and WebGL](#canvas-and-webgl) · [Product demos in markup](#product-demos-in-markup) · [Quality tiers](#quality-tiers) · [Loading](#loading) · [Check it](#check-it)

Read this after `award-level.md`, before building a generated visual, a scroll scene or an animated product demo. That file says what the page must achieve. This one says how to build it so it stays fast, accessible and maintainable.

## Pick the technique from the visual

Decide what the visitor should see. Then pick the lightest tool that can draw *that*. Static CSS is right only when the visual is still.

| The visual | Build it with |
|---|---|
| Interface states changing, counters, typing, progress, a product demo playing | HTML and CSS keyframes, with a small script for sequencing. `steps()` for sprites, carets and tickers |
| Lines drawing, shapes morphing, diagrams, light streaks, animated icons | Inline SVG with CSS or the Web Animations API (`stroke-dashoffset`, `clip-path`, masks) |
| Pixel, dither, grain, particle, map and data fields: anything drawn per cell | Canvas 2D. For pixel styles, draw to a small buffer and scale it up |
| Sky, terrain, fluid, light, depth, gradients that move like material, 3D objects | WebGL2 with a fragment shader. Hand-written for one full-screen shader; Three.js or OGL once there are meshes, cameras or post-processing |
| A story told by scrolling: pinned stage, sequenced timeline, words revealing | A tall track with a sticky stage (below). GSAP ScrollTrigger for sequenced timelines; CSS `animation-timeline` for simple scrubs |
| A change of theme, page or large layout | The View Transitions API |
| Filmed or pre-rendered motion | Video: muted, inline, poster frame, short loop, a pause control |

Facts checked December 2026; check again before relying on them:

- GSAP and all its plugins are free, commercial use included, under Webflow's standard licence. It is not an open-source licence: read it before using GSAP inside a site-builder product.
- Three.js, OGL and Lenis are MIT-licensed.
- CSS scroll-driven animations: Chrome and Edge 115, Safari 26, Firefox reported from 159. Put them behind `@supports (animation-timeline: view())` with a still fallback.
- Same-document view transitions work in all three engines. Cross-document ones are still partial in Firefox. Guard with `if (document.startViewTransition)`.

Read the current documentation of a library before writing against it: animation and 3D APIs change between major versions. Name each library in the plan beside the scene it renders.

## The default kit

What the reference sites run, and the starting point for a Persuade page unless the brief or the repository says otherwise:

| Job | Use | Seen in |
|---|---|---|
| The star: a 3D object or scene | Three.js (WebGL2), with a real model, lighting and depth of field | 9 of the 12 reference sites render with WebGL |
| A 2D world: dither, particles, generated texture | Canvas 2D, hand-written | 3 of the 12 |
| Timelines tied to scroll, pinning, text splitting | GSAP with ScrollTrigger | The sites whose star travels with scroll |
| Scroll that feels weighted | Lenis | Used together with GSAP |
| Moving between pages | View Transitions API, or a GSAP cover | |

Rules for the kit:

- **The star travels on one timeline.** Position, rotation and material are keyed to page progress from 0 to 1, so the object can be followed from the first screen to the last.
- **An entrance is a real preload**, not a delay: it counts actual assets, and the page is usable the moment they arrive.
- **Say when the light version is showing.** With no GPU, reduced motion or a slow device, serve a still or 2D version, and offer a link to load the full scene anyway.
- These sites ship 1 to 2MB of JavaScript. That is their cost, not a target: keep the scene in its own chunk, load it after the text, and stay inside the budgets in `award-level.md` for the first paint.
- A single-file page with no build step can still load Three.js, GSAP and Lenis as ES modules from a CDN; pin the versions.

## Stack

Use what the project already uses. For a new site, when the owner has no preference:

| The site | Stack |
|---|---|
| Marketing site, mostly content | A static-first framework such as Astro: HTML is sent ready, each scene ships its own script |
| Marketing pages that live inside a product app | The app's framework (Next.js and similar), pages rendered on the server, scenes as lazy client components |
| One file, no build step | A hand-written canvas or shader in a module script. A full-screen shader needs about sixty lines of WebGL and no library. If a library is needed, pin its exact version |

Whatever the stack, text and links are in the HTML the server sends (`search-visibility.md` explains why).

## Scroll scenes

1. **Structure.** A track taller than the screen, and inside it a stage with `position: sticky; top: 0; height: 100svh`. Progress is how far the track has travelled, from 0 to 1.
2. **Everything is a function of progress.** Then the scene reverses for free, can start anywhere and is easy to test at fixed points.
3. **About one screen of scroll per beat.** A scene with three beats is a track of three to four screens. Much longer than that and people give up.
4. **One driver.** One passive scroll listener or one ScrollTrigger writes progress to a CSS custom property or passes it to the canvas. Measure sizes on resize (`ResizeObserver`), never inside the scroll handler.
5. **Readable at every stop.** People stop halfway. No state where text is half visible or two beats overlap.
6. **Native scrolling stays native.** Do not change distance or speed. A smooth-scroll library is optional polish, added after the scene works without it, off under reduced motion, and touch scrolling left alone.
7. **Anchors land on a finished beat**, and the navigation shows which section is in view.
8. **Without scripts** the track has normal height and the stage shows its final state. Switch tall tracks on from a class that the script sets.

**Text that reveals with scroll:** split into words (not letters) and keep them as ordinary inline text so assistive technology reads the sentence. Words not yet reached are dimmed, not removed. Under reduced motion all are shown.

## Canvas and WebGL

- **Size.** Backing store is CSS size times `min(devicePixelRatio, 2)`, and 1 to 1.5 on the low tier. Resize from a `ResizeObserver`.
- **One loop.** One `requestAnimationFrame` loop for the page; scenes register a draw function. A scene draws only while on screen (`IntersectionObserver`) and while the tab is visible (`visibilitychange`). A scene that is not animating draws once and stops.
- **Time, not frames.** Advance by elapsed time, clamped (about 50ms), so slow frames do not jump and fast screens do not speed up.
- **Pixel and dither styles.** Render at low resolution (one cell of 6 to 10 CSS pixels), scale up with `image-rendering: pixelated`, and dither between three to five palette colours with an ordered (Bayer) matrix. Cheap at any screen size.
- **Shaders.** One full-screen triangle; uniforms for time, resolution, scroll progress and pointer. Keep noise to four or five octaves. Handle `webglcontextlost` by showing the poster.
- **Few contexts.** One WebGL context per page where possible: browsers cap them and each costs memory. Canvas 2D contexts are cheap by comparison.
- **Colours from the page's tokens.** Read the CSS custom properties into the scene, so a theme change carries through.
- **Seeded randomness.** The composition is designed, and screenshots repeat. Leave a quiet area where text sits.
- **Pointer response** is a bonus: small, eased, and never needed to understand the page.
- **Accessibility.** The canvas is `aria-hidden` when decorative, or has `role="img"` and a one-sentence label when it shows something. All words are HTML outside it.

## Product demos in markup

Build the product's interface fragment in real HTML and CSS, not as a screenshot: it stays sharp, follows the theme, can be translated and can move.

- A short script: three to five states, each held long enough to read, six to twelve seconds in all, a pause, then again. It starts when in view and stops when out.
- One thing changes at a time. Numbers use tabular figures so the layout does not shake.
- Data is realistic and specific to the subject. Where a figure could be read as a claim, label it "Example".
- To a screen reader the demo is one picture: `role="img"` with a sentence saying what it shows, not a stream of changing numbers.
- Under reduced motion, show the most informative state, still.

## Quality tiers

Design three versions of each scene: **full**, **low** and **still**.

- Decide the tier once at start and set it as a class on `<html>`; CSS and scenes read it.
- **Still** when `prefers-reduced-motion` is set, when scripts fail, or when WebGL is unavailable: a poster, or the first frame drawn in CSS.
- **Low** when the device hints at it: `navigator.connection.saveData`, `hardwareConcurrency` of 4 or fewer, `deviceMemory` of 4 or less. These hints are missing in some browsers, so also measure: if frames in the first second of a scene average over about 24ms, step down.
- Low means lower resolution, fewer cells or octaves, no blur filters, a shorter track. It is a designed version, not a broken one.

## Loading

- **First paint never waits for a scene.** HTML and CSS paint the headline and a poster (a CSS gradient or a small image in the scene's colours). Then `import()` the scene when the browser is idle or the scene nears the viewport, and fade it in over the poster.
- **Heavy libraries live in the scene's own chunk**, never in the entry bundle. Three.js is about 170KB compressed; ask whether a hand-written shader would do.
- **No layout shift.** Stages and canvases get their size from CSS before any script runs.
- **Fonts**: self-hosted or preloaded, `font-display: swap`, fallback metrics matched with `size-adjust`.
- **Expensive effects**: `backdrop-filter` and large blurs are few and small, and off on the low tier. `will-change` only while something animates.

## Check it

Add these to the *Critique* in `frontend-design.md`:

1. For each scene, capture the start, every beat and the end, at desktop and phone width. Look at every capture.
2. Capture again with reduced motion emulated, and with scripts disabled. Both must show a complete page.
3. Throttle the processor (four times slower) and scroll each scene. Note stutter and whether the low tier engages.
4. Read the console: no errors, no lost contexts.
5. A headless browser often has no graphics card. A blank or slow WebGL canvas there is not proof either way: check in a real browser, or say it was not checked.
6. Fetch the raw HTML and confirm the headings and text are in it.
