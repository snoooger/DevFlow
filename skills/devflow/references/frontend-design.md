# Frontend design: deliberate, specific, not generated-looking

Contents: [What wins](#what-wins) · [Which kind of surface](#which-kind-of-surface) · [Apps and dashboards](#apps-and-dashboards) · [References](#references) · [Direction record](#direction-record) · [Check the direction against your defaults](#check-the-direction-against-your-defaults) · [Defaults to notice](#defaults-to-notice) · [Craft rules](#craft-rules) · [Words](#words) · [Critique](#critique)

An interface looks generated when nobody decided anything: each choice fell to the most common value. The fix is not a list of banned styles. It is making the decisions on purpose, writing them down so they can be checked, and carrying them through to the details.

## What wins

1. The user's brief. If they ask for a specific look, build that look, including one listed under *Defaults to notice*.
2. The existing design system. Inside a product that has tokens, components or brand rules, use them. Do not introduce a second style. Refining a screen is not permission to redesign it.
3. Only where both are silent do the choices below become yours.

## Which kind of surface

They fail in opposite ways, so decide first.

| Surface | Job | Fails by |
|---|---|---|
| **Persuade**: landing page, marketing site, portfolio | One message, shown more than told, remembered | Template sameness: it could belong to any product. Walls of text with no picture of the thing |
| **Operate**: dashboard, admin, tool used for hours | Get work done fast and calmly | Novelty without purpose; low density; decoration |
| **Read**: docs, articles, long text | Comfortable sustained reading | Poor measure and rhythm; clutter around the text |

On an Operate surface, familiar patterns are a feature: standard controls, dense tables, quiet colour, no entrance animation. Distinctiveness comes from precision, not surprise.

For a Persuade surface, also read `award-level.md`: the bar there is a visual-led page at the level of a juried "Site of the Day", with its numbers for type, motion and performance. Read `visual-engineering.md` before building its scenes, and `search-visibility.md` if the page should be found.

## Apps and dashboards

An Operate surface is judged by how fast a regular user gets work done on their hundredth visit.

- **Use the project's component library.** For a new project, start from accessible primitives (a headless or copy-in component set). Never hand-build a dialog, menu, combobox, date picker or toast: focus handling and screen-reader behaviour take years to get right.
- **Tokens first.** Colour, type scale, spacing, radius and shadow are named variables. Components read tokens, never raw values. A second theme is then a second set of values.
- **Layout holds still.** Navigation, page title and primary action sit in the same place on every screen. Content changes; the frame does not.
- **Tables** for anything compared across rows: sortable, filterable, paginated, a sticky header, numbers right-aligned, row actions at the end, bulk actions when rows can be selected. On a phone, drop columns by priority or turn each row into a card; never shrink the text.
- **Forms**: a visible label on every field, validation when the field is left and again on submit, the error beside the field in words that say how to fix it, the submit button disabled only while submitting. Keep what the user typed when something fails.
- **Feedback at the place of action.** Show the result where the user acted. Apply safe changes at once and offer undo. A toast is for things that happened elsewhere.
- **Speed is a feature.** Respond to every action within about 100ms, even if only with a pending state. Load the screen's frame first and its data after.
- **Charts** answer one question each. Labelled axes, values readable without hovering, colour that survives colour-blindness, and a table for the same numbers.
- **Text grows.** Translated strings run about a third longer. No text in images, no sentences built by joining fragments, and dates, numbers and money formatted by locale.

## References

Look before you decide. With a browser in the session (`tools.md` says which to use), spend a few minutes on real sites before writing the direction record. Without one, say that no references were viewed.

1. Open the user's own references first, if they named any.
2. Open two leaders in the subject's category. They show what users of this kind of product expect, and what the rut looks like.
3. Open two or three award-level sites from outside the category (Awwwards Sites of the Day, FWA, Godly, siteinspire; Mobbin for product interfaces).
4. For each, capture the first screen at desktop and phone width and scroll the whole page. Note one line each: the idea, the type system, how the first screen is composed, what moves and when, how it is rendered (CSS, SVG, canvas, WebGL, video), what happens on a phone.
5. Write what you take from each as a principle ("the headline is the only image", "one pinned section carries the story") and what you leave.

Take principles, never material: no copied code, assets, text or whole compositions, and no hot-linked files. Five sites is enough. References inform the direction; they do not replace deriving it from the subject. List them in the direction record.

## Direction record

Before writing interface code for anything new, write this down: in the plan for Specified work, otherwise in `docs/DESIGN.md` or, for a single-file page, a comment block at the top of the file. The reply carries only the idea, in one sentence. Every field must be concrete enough to check the result against. If a field reads like a mood ("clean, modern, trustworthy"), the direction is not decided yet.

- **Subject and reader.** What the product is, who is looking, and what they should do or understand. If the brief does not say, propose it and mark it as your call.
- **Source material.** Things only this subject has: its object, its place, its motion, its material. Choose **one** to be the star of the page, rendered with real light and depth (3D, canvas or photography), not drawn flat and scattered. A cork coaster turning in warm light is a star; ledgers, stamps and receipts strewn as decoration are a costume.
- **The rut.** One line on what a page in this category usually looks like, and one on the obvious opposite of that. Both are defaults; aim at neither. Escape it with a stronger idea carried all the way through, not with surface noise added to an ordinary layout.
- **References.** The sites you looked at and the principle taken from each.
- **Family** (Persuade surfaces). Quiet luxury, loud and expressive, or technical and precise, from *The house finish* in `award-level.md`, with the reason.
- **Colour.** The strategy first (for example: ink on paper with one signal colour; a dark tool with colour only for status; two brand hues in tension), then four to six named values with their roles. Decide light or dark from where and when it will be used, not from fashion.
- **Type.** The families and what each is for, chosen for this subject, and the scale. One family is often enough; if two, make them clearly different.
- **Layout.** One sentence and a rough text wireframe of the main view, including what is aligned to what.
- **The one thing.** The single element meant to be remembered. Everything else stays quiet. On a Persuade surface this is the **visual world**: what is drawn or rendered, from which source material, with which technique, and which scene is the peak.
- **Motion.** What moves and why. "Nothing on load" is a valid answer for an Operate or Read surface. A still Persuade page needs a reason from the brief.
- **Voice.** Three real sentences of interface or page copy in the intended tone.

Do not ask the user for hex codes, font names or to choose between named styles. Ask what the thing is for and who uses it; the rest is your job, labelled as your call.

## Check the direction against your defaults

Before building, reread the record and ask of each field:

- Could someone have guessed this from the product category alone? From the category plus "not the usual"?
- Would I have written the same field for a different product in the same category?
- Is it one of the looks in the next section, arrived at without a reason from the source material?

Revise the fields that fail, and say what you changed and why. Then build to the revised record.

## Defaults to notice

As of late 2026 these are the commonest marks of an interface nobody directed. Each is legitimate when the subject calls for it; together, or without a reason, they read as generated. This list ages: treat it as examples of the pattern, not as the pattern.

**Whole looks**

- Purple or blue-to-violet gradients on a white or dark ground.
- Warm cream background, serif display type, terracotta or clay accent.
- Near-black background with one neon accent.
- Newspaper styling: hairline rules, zero radius, dense columns.
- The kit: content cut into identical rounded cards with the same grey shadow and a gradient wash.

**Structure**

- A row of three identical cards, each an icon, a heading and two lines. *Instead:* show the thing itself, give unequal items unequal space, or use a plain list.
- On a Persuade page, section after section of heading, paragraph and boxes, with the product never shown. *Instead:* a scene per section (`award-level.md`).
- Cards inside cards.
- A small tracked-out ALL-CAPS label above every heading. *Instead:* let the heading do the work.
- `01 / 02 / 03` markers on content that is not a sequence.
- A strip of big numbers with small labels under the hero.
- Everything centred. A coloured stripe down one side of a rounded box.
- The same padding and the same gap everywhere.

**Type and colour**

- One word of the headline in italic, bold or the accent colour.
- Gradient-filled text. Glow shadows.
- Monospace for labels and numbers as a "technical" costume, where nothing is code.
- Grey text on a coloured surface. *Instead:* tint the secondary text from the surface's own hue.
- A neutral grey screen with one accent colour and nothing else decided.

**Motion**

- Every section fading and sliding up as it scrolls in.
- A lift or scale on every card on hover.
- Bounce and spring easing on interface controls.

**Details**

- Emoji as icons. An arrow appended to every link and button. A row of metadata joined by middle dots.
- "Learn more", "Get started", "Explore" on buttons.

**Claims**

- Invented testimonials, customer logos, user counts, ratings, statistics. Never. If the page needs proof and none exists, leave the section out and tell the user what to supply.
- Demo data is fine when it is realistic, specific to the subject, and obviously an illustration.

When you remove a default, put a decision in its place. Removing purple and reaching for the next most common colour has decided nothing.

## Craft rules

These are the ones that are easy to miss; the basics are assumed.

**Hierarchy and space**

- Establish hierarchy with size, weight and text colour before adding boxes, borders or backgrounds.
- More space above a heading than below it: a heading belongs to what follows.
- Space between groups clearly larger than space within them. A base unit of 4 gives the in-between steps an 8-only scale lacks.
- Product UI uses a fixed type scale with close steps; fluid, dramatic scales are for Persuade surfaces.

**Type**

- Body text in a 45 to 80 character measure. `text-wrap: balance` on headings, `pretty` on paragraphs.
- Light text on a dark ground needs a little more line height and weight than the same text dark on light.
- Tabular figures, right-aligned, for columns of numbers. Format dates, numbers and currency with the platform's locale API, not by hand.

**Colour**

- Build ramps in a perceptual space such as OKLCH, and reduce chroma toward white and black.
- Dark mode is designed, not inverted: surfaces get lighter with elevation, accents lose saturation. Set `color-scheme`.
- Style the parts browsers leave default: selection, caret, focus ring, scrollbar where appropriate.

**States**

- Every interactive element: hover, visible keyboard focus (`:focus-visible`), active, disabled, loading.
- Every data view: loading, empty, error, success. Empty has several causes (first use, no results, filtered out, no permission, failed) and each needs its own message.
- Skeletons in place of content rather than a spinner in the middle of it.
- Prefer undo to a confirmation dialog when the action can be reversed.
- State that a user would want to share or return to (filters, tab, page) lives in the URL.

**Motion**

- Motion that answers an action (open, expand, confirm) is useful; motion that plays unprompted needs a reason.
- Exits faster than entrances. Hover never moves a neighbouring element.
- Animate named properties, never `transition: all`.
- Content is visible by default, so a failed script does not leave a blank page.
- With reduced-motion set, use fewer and gentler transitions, not necessarily none.

**Layout mechanics**

- Overlays use `dialog` or popover, not absolute positioning inside a clipped container.
- Flex children need `min-width: 0` before their text can truncate.
- Images have explicit width and height.

**Accessibility floor**

- Text contrast at least 4.5:1, large text 3:1. A ratio just under the line fails; do not round up.
- Pointer targets at least 24 by 24 CSS pixels (WCAG 2.2 AA); make primary touch controls larger.
- Everything works from the keyboard. Meaning is never carried by colour alone. Never block paste.

## Words

Copy can make a page feel as templated as its layout.

- **Portability test.** Could this sentence move to another product unchanged? Then it says nothing about this one. Replace it with a fact or a decision, not with a synonym.
- Name things as the user would, not as the system does.
- A button says what happens when it is pressed, and the action keeps the same name through the flow: "Publish", then "Published".
- Errors say what went wrong and what to do next.
- Sentence case. Plain verbs. No hype vocabulary, no stacked adjectives.
- Watch for the prose habits listed under *Generated prose* in `docs.md`; one instance is a choice, a page full of them is a tell.

## Critique

Compiling is not evidence that an interface is right.

1. Open the page in a browser and capture it at phone width and desktop width, then **look at the captures**. Confirm they show the real page, not a blank or error state. Read the console for errors. If you cannot open or capture it, say the interface has not been checked visually.
2. Before running any automated checks, judge it against the direction record: is the one memorable thing actually the most prominent? Does each field match what was built?
3. Blur your eyes or shrink the screenshot. What stands out should be what matters most.
4. Drive every state: empty, long text, many items, error, keyboard only.
5. Scan *Defaults to notice*. For each one present, either name the reason from the direction record or change it.
6. Remove one thing. There is nearly always a decoration that serves nothing.
7. For a Persuade surface, put your build beside one reference in a second tab. Name the first thing that makes yours look weaker, and fix that.
8. Fix what you found and capture again. Stop after two rounds (three for an award-level page, see `award-level.md`) and report what remains.

Show the user the screenshots. For large visual decisions, the judgment is theirs: present what you built and why, and ask.
