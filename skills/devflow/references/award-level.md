# Award-level pages: the bar for Persuade surfaces

Contents: [The house standard](#the-house-standard) · [The house finish](#the-house-finish) · [What a jury scores](#what-a-jury-scores) · [Visual first](#visual-first) · [Clean versus award-level](#clean-versus-award-level) · [Type and space](#type-and-space) · [Motion](#motion) · [Techniques](#techniques) · [Budgets and floors](#budgets-and-floors) · [Imagery](#imagery) · [How it goes wrong](#how-it-goes-wrong) · [Score before you show](#score-before-you-show)

Read this with `frontend-design.md` for a landing page, marketing site, portfolio or launch page. Aim at the level of a juried "Site of the Day" unless the brief asks for something plainer. It does not apply to dashboards and tools: there, calm and speed are the craft.

## The house standard

The owner of this skill wants pages that impress by what they show, not by what they say: **visual-led, not text-led, and built with real rendering and motion technology, not static CSS alone.**

When the owner has named reference sites, in the brief or in `CLAUDE.md`, those set the level. With a browser, open one when you need to calibrate. They are a bar, not a template: a new page gets its own idea, palette, type and visual. The standard:

- **A visual world generated in code.** Dithered pixels on canvas, a sky and hills in a WebGL shader, light streaks in CSS and SVG. Never stock pictures.
- **The product plays in front of the visitor.** Interface fragments built in markup, with states that change, numbers that count and messages that arrive.
- **Scrolling tells the story.** Pinned stages, timelines tied to scroll position, text that reveals as you move.
- **Few words, set large.** Headlines of two to ten words at 80 to 140px; supporting lines of a dozen words.
- **Engineering under the show.** A lighter tier for weak devices, a still version for reduced motion, lazy loading, dark mode, several languages, structured data.

## The house finish

Drawn from a dozen sites the owner named as the bar (December 2026). They differ widely in mood. What they share is **full commitment to one idea**, carried by rendering, type and motion.

### Eight things every such page has

1. **A star.** One object or world, rendered in 3D or on canvas, that the page is about: a bottle cap, a cork coaster, a drinks can, a desk seen from above, a video shop, a pixelated sphere. It may be the product itself, made beautiful. It is never a pasted illustration or a flat themed costume.
2. **The star travels.** It turns, moves, opens or changes with scroll through the whole page, not only in the hero.
3. **An entrance.** A moment before the page: a loader that counts, a single key to press, a name alone on the screen. Short, and skipped under reduced motion.
4. **Type as image.** Either enormous (filling the viewport width, cropped by the edge, a figure such as "$760M+" as the whole screen) or a refined serif or thin grotesque set large and calm. Never medium.
5. **Few words per screen.** One message, much space.
6. **A committed palette.** One dominant colour and neutrals. Saturated or muted, but one decision.
7. **A change of key midway.** Dark turns to light, giant scale turns small, the 3D scene gives way to a plain editorial section. A page in one key throughout reads as a template.
8. **Finished detail.** A floating capsule navigation, designed hover and cursor states, page transitions, a lighter version when there is no GPU, said plainly on the page.

### Three families: choose one, do not mix

| Family | Feels like | Type | Colour | The star | Motion |
|---|---|---|---|---|---|
| **Quiet luxury** | A private bank, a craft object, a studio | A condensed or classic serif, often with one italic phrase; or a thin grotesque. Weight 300 to 500 | Warm neutrals, earth, soft daylight; one muted accent | A photographed or softly lit 3D object or landscape, shallow depth of field | Slow: fades, parallax, the object turning a few degrees |
| **Loud and expressive** | A drinks brand, a designer's portfolio, a game | Display faces with character (blackletter, swash, chrome), filling the screen | One or two saturated hues at full strength, gradients between them | Playful 3D that tumbles, collides or can be thrown; characters | Fast and physical: inertia, overshoot on objects, marquee rows |
| **Technical and precise** | A developer tool, a fund, an AI platform | A neutral grotesque at regular weight, tight; small mono labels only where data is shown | Near-black or near-white, one bright accent, hairlines | Light, particles, a data-driven shape, live interface panels | Exact: scrubbed timelines, counters, grid reveals |

Pick the family from the subject and the audience, write it in the direction record, and commit: type, colour, star and motion all from the same row. A quiet-luxury layout with a loud typeface is the commonest way to miss.

### Check the first screen and the whole scroll

1. **Squint.** At thumbnail size the first screen is one picture and one line of text.
2. **Name the star** in three words, and point to where it is on every second screen of scroll.
3. **Find the change of key.** If every screen has the same background and scale, add one.
4. **Swap.** Put your screenshots beside the reference sites. If yours looks more ordinary, flatter or more hesitant, it is not finished.

## What a jury scores

Awwwards juries score four things: **design 40%, usability 30%, creativity 20%, content 10%** (awwwards.com/about-evaluation, checked December 2026).

Read the weights literally. Seventy percent is craft and whether the site works. A page that is slow, hard to read or broken on a phone loses more than any effect wins back. So the show is built on the floors in *Budgets and floors*, never instead of them.

## Visual first

Every screen of scroll carries a visual that makes the point. The words caption it.

- **Two tests per screen.** Cover the words: can a visitor still tell what the product does? Cover the visual: if nothing is lost, it was decoration. Fix whichever fails.
- **Word budget.** Hero headline: ten words or fewer, in three lines or fewer. Hero support: about fifteen words. Section heading: about six. An item's description: about eight. Roughly forty words in view at once. Longer explanation belongs in the FAQ, the docs or a detail page.
- **The text-led pattern to replace:** a heading, a paragraph and a row of cards with an icon and two lines each. Replace it with a scene: the product doing the thing, a diagram that moves, a generated picture of the subject, real numbers changing.
- **Fewer words must be better words.** Each one still passes the portability test in `frontend-design.md`. A vague three-word headline is worse than a specific eight-word one.
- **The words still exist as HTML.** Headings and supporting text are real text in the page, never baked into a canvas or an image. Search engines, AI crawlers and screen readers see only that (`search-visibility.md`).

## Clean versus award-level

A clean page has no mistakes. An award-level page also has these:

- **An idea.** One sentence that ties something only this subject has (see *Source material* in the direction record) to a visual world. Test: what will a visitor describe an hour later? "A nice mood" fails.
- **A first screen that is a scene.** The visual world and the headline together, showing what the thing is. Type alone as the picture only when the brief asks for a typographic page.
- **One visual world, several scenes.** One rendering style, one palette, one way of moving, used across the whole page. Each main section is a scene in that world. Scenes in one style add up; scenes in different styles compete. One scene is the peak: the largest and the most interactive. The others are quieter.
- **The product at work.** Its real interface, built in markup or captured, with realistic data. A page that never shows its product fails whatever else it does.
- **Something to do.** At least one element the visitor can operate that demonstrates the product, not only decorates the page.
- **Finished edges.** Text selection, focus ring, link hover, 404 page, favicon, share image, font loading without a jump, the footer, dark mode where the product has one.

## Type and space

Starting points, to adjust to the typeface and the idea:

| | 1440 wide | 390 wide |
|---|---|---|
| Hero headline | 80 to 110px | 44 to 50px |
| The one oversized statement (often the closing call) | 130 to 140px | 52 to 64px |
| Section heading | 52 to 75px | 32 to 40px |
| Hero support | 18 to 21px | 16 to 17px |
| Body | 15 to 16px | 16px |

- Display sizes: line height 0.9 to 1.05, letter spacing about -3.5% to -5.5% of the size. Body: no negative spacing.
- Each level about 1.3 times the next or more. Labels may go down to 11 or 12px; nothing a visitor must read is under 13px.
- A two-tone headline (the last line in a quieter tone) is a way to pace a long headline. Use it once, not on every heading.
- The hero has the first screen to itself.
- Space between sections on desktop from about 128px. A section that is mostly empty has lost its composition, not gained elegance.
- One page frame (for example a 12-column grid in a wrap of about 1280px) and visible alignment to it. Scenes may run full width.
- Never set words over the busy part of a picture: compose the visual with a quiet area where the text sits.

## Motion

On a visual-led page, motion is material, not garnish. Expect all of these:

- a load sequence, once;
- scroll scenes: pinned stages whose content follows scroll position;
- product demos that play in a loop;
- slow ambient movement inside the visual world;
- small feedback on every control.

One rule keeps it readable: **in any one screen, one thing moves for attention at a time.** Ambient motion is slow (cycles of several seconds) and low in contrast, so it never competes.

| Kind | Duration |
|---|---|
| Feedback (hover, press) | 100 to 150ms |
| State change (menu, toggle) | 150 to 300ms |
| Layout change or view transition | 300 to 500ms |
| Focal entrance | 500 to 800ms |
| A step in a product demo | hold 1.2s or more so it can be read |

- Easing: `cubic-bezier(.2,.8,.2,1)` for interface changes; `cubic-bezier(.16,1,.3,1)` for entrances; `cubic-bezier(.65,0,.35,1)` for travel across the screen; `steps()` for sprites, carets and tickers. No bounce on interface controls.
- Exits run faster than entrances.
- **Load sequence**: the headline is readable within about 1.2 seconds. The visual world may keep arriving after that.
- **No preloader** unless heavy assets truly must arrive first; then show real progress. Prefer a poster that the scene fades in over.
- **Scroll scenes** are reversible and never change how far or how fast the page scrolls. Build them as `visual-engineering.md` describes.
- **Hover** only for fine pointers (`@media (hover: hover)`), and small: move a child, not the hovered box.
- **Between pages and themes**: the View Transitions API.
- Leave out, unless the idea calls for it: the same fade-up on every section, tilting cards, carousels, logo marquees, custom cursors and magnetic buttons.

## Techniques

Choose the technique from the visual, then build it properly. `visual-engineering.md` has the table of techniques and the rules for canvas, shaders, scroll scenes, product demos, quality tiers and loading. Read it before building the first scene.

Static CSS is the right answer only when the visual is still. A library that renders a scene the visitor sees is part of the requirement. A library that renders nothing they see is over-engineering. Name each one in the plan beside its scene.

## Budgets and floors

Usability is 30% of the score, and these are how it is lost:

- Largest content visible within 2.5s, interaction response under 200ms, layout shift under 0.1, on a mid-range phone. The headline and a poster paint first; scene code loads after.
- Smooth while scrolling: frames under about 16ms on a good device, and a lighter tier where they are not.
- About 450KB of compressed JavaScript for the page as a warning line. Any single file heavier than the rest of the page together gets questioned by name.
- All content readable with scripts off or failed.
- Under reduced motion, show a finished still state with nothing hidden. Keep colour and opacity feedback.
- On phones: a lighter version of each scene, no reliance on hover, tap targets you can hit, no sideways scroll.
- Keyboard path through everything. Text contrast as in `frontend-design.md`, measured over the visual at its busiest.

## Imagery

In order of preference:

1. The owner's real product shown working, and their real photographs or footage. Ask for them early: it is one of the few questions worth blocking on.
2. A visual world generated in code from the subject's source material: canvas, shader, SVG.
3. Openly licensed pictures of the subject's world, credited on the page and listed in the report.
4. Type and colour alone, only when the brief asks for a typographic page.

Never present a stock or generated picture as the owner's product, people or place. Never invent reviews, logos or figures; label demo data as an example where it could be read as a claim. Video is muted, inline, has a poster frame, loops briefly and can be paused.

## How it goes wrong

- **Text-led.** Screens that are only words and boxes.
- **A visual from nowhere.** Gradient blobs, generic particles, a spinning shape with no tie to the subject. The visual comes from the source material or it is wallpaper.
- **A costume instead of a star.** The subject's props drawn flat and scattered as decoration: paper, stamps, tape. One object rendered with real light and depth is a star; many flat ones are a theme.
- **Half commitment.** A bold idea in the hero and a template below it; or a family's type with another family's motion.
- **A still page where the idea needed motion.** The technique was chosen for convenience, not for the visual.
- Effects covering weak type, spacing or copy. Fix the fundamentals first; they are 40% of the score.
- Scenes in clashing styles, or several things moving for attention at once.
- Scroll hijacking. Content hidden until a script runs. Text drawn only in a canvas.
- Stutter on ordinary devices, with no lighter tier and no still version.
- "Bold" done as merely bigger. When everything is louder, the page reads flatter.

## Score before you show

After the *Critique* steps in `frontend-design.md`:

1. Capture every screen of scroll. For each, name the visual and count the words. A screen with no visual, or with far more than forty words, goes on the fix list (FAQ, legal and footer excepted).
2. Score your own screenshots from 1 to 10 on design, usability, creativity and content. Combine with the weights above.
3. Where the session has subagents, give a fresh one only the brief and the screenshots and ask for the same scores. It is a fairer juror than you are.
4. List the three problems that cost the most points. Fix them. Capture again.
5. Stop after three rounds. Report the score, the weakest criterion, and what would raise it that only the user can supply (real photographs, real product screens, a sharper idea).

A self-score flatters. Report it as an estimate, not as a prediction of any award.
