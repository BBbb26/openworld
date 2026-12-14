# Pixel UI components

The game's shared interface: its DOM components, their theme and layout rules, the component workshop and the
browser checks (built in PR #177). New panels are built from these components.

Run the game locally and open `http://127.0.0.1:5173/ui-lab.html` for the interactive component
workshop (`?lang=en` for English). The workshop runs without a world or model service, and is not
included in the production build. It includes inventory, journal, settings and trading examples,
all control states, nested confirmations, keyboard navigation, and screen-edge context menus.

The reusable DOM components live in `packages/runtime/src/ui/components/index.ts`. They receive
content and callbacks; game state and worker messages stay with their callers:

```ts
import { button, createWindow, element } from '@openworld/runtime/src/ui/components/index.ts'

const panel = createWindow({ title: '旅途日志', size: 'md' }, [
  element('p', '', ['渡口的守船人正在等你。']),
])
panel.footer.append(button({ label: '继续旅程', tone: 'primary', onClick: () => panel.hide() }))
panel.show()
// Keep the handle for reuse; call panel.destroy() when its owner is disposed.
```

`mountWindow(surface, { onClose, view, size })` adapts an existing panel without replacing its
business nodes, event handlers or data attributes. It builds fixed header/footer areas around a
scrollable body, remembers focus and scrolling across renders of the same `view`, and integrates
with the shared keyboard manager. Existing `PanelFactory`/`PanelContext` extensions remain valid;
an optional `GamePanel.hide()` releases transient work when a panel closes through any path.
Use `choiceTile({ label, artwork, selected, onClick })` for named item choices. Its separate
art and label rows keep long names aligned; `pixelArtwork()` trims transparent preview padding
and preserves sprite proportions in a 64×48 inset, without modifying the source used in the world.
The building palette in `ui/building.css` arranges these choices into three, two or one column
according to its available width and keeps its header outside the scrolling catalogue.
Use `confirmDialog()` for nested choices and `trackFloating()` for anchored popups; dispose the
tracking callback when its popup closes. `itemSlotHtml()` is the trusted-template adapter for
frame-rendered item grids; pass names and attributes separately, never interpolate player input
into its HTML content.

The theme has one ownership chain, held by CSS layers (`theme.css`: `legacy, theme, components, layout`):
`tokens.css` (the palette, the type scale and the dimensions), `components.css` (shared chrome), then the `layout`
layer: `layout.css` (game compositions and responsive behaviour), `details.css` (the panels' smaller parts and the
HUD's words over the world: a speech slip, a place's name, the zone plate, the experience line, a shop's purse) and
a file per large panel (`inventory.css`, `crafting.css`, `questlog.css`, `skilltree.css`, `worldmap.css`,
`building.css`, `cover.css`, `creator.css`, `fishing.css`). A game's own panels (`games/openworld/client/src/ui/*.css`,
loaded when first opened) are written in `@layer layout` and read the same tokens. A layer beats specificity: the
older content-specific sheets (`game.css`, `polish.css`) are in `legacy` and show only where no later layer speaks,
so a leftover there is fixed by saying the property in `layout`, never by a stronger selector. `research.css` and
the tail of `game.css` are unlayered and beat every layer; that is for the few rules that must.

The look (2026-12-13) is one, everywhere — the title, the HUD, every window, a game's own panels, the workshop
and the boss studio: **night and gilt**. Deep indigo surfaces lit from above, gilt hairlines and frames, ivory
words; nothing is rounded but what is a picture (the clock's dial, a skill's medallion, a portrait).

- Surfaces, from the deepest: `--ui-void` (outlines, hard shadows), `--ui-night` (a sunk well), `--ui-dusk` (a
  window's paper), `--ui-slate` (a raised card, a button), `--ui-line` / `--ui-line-light` (a hairline, a lit edge).
  As gradients: `--ui-paper-grad`, `--ui-wood-grad` (a window's head), `--ui-tray-grad` (the HUD's trays),
  `--ui-button-grad`, `--ui-card-bg`, `--ui-well-bg`; `--ui-weave` is a faint weave so a large surface is never flat.
- Words: `--ui-ink` (ivory), `--ui-muted`, `--ui-faint` (what is read last; on a lit, selected surface use
  `--ui-muted`), `--ui-ink-dark` (words on gilt). Text keeps a contrast of 3.2 or more against what it lies on.
- One meaning a colour: gilt (`--ui-gold`, `-light`, `-dark`, `-deep`; `--ui-primary-grad`) is the one action of a
  window and what is of value; lit violet with a gilt rule under it (`--ui-selected-grad`) is what is chosen;
  ember (`--ui-danger` words, `--ui-red` fill) is harm and what cannot be undone; green (`--ui-good`, `--ui-green`)
  is done and enough; `--ui-info` is where and how; lavender (`--ui-spirit`) is the companion and what the world
  is learning. The only light surfaces are gilt ones and the slip of ivory paper a spoken line is written on.
- The type is Fusion Pixel on its 12px grid: `--ui-label` 12 (a count, a key, a note), `--ui-body` and
  `--ui-control` 18 (what is read, a button; the control 12 on a narrow screen), `--ui-title` 24 (a window's title,
  a heading, a spoken line), `--ui-display` 36, `--ui-cover` 48. No other size is used.

The window frame is an original nine-slice SVG (`ui/assets/window-frame.svg`, 36×36 sliced at 12 and drawn 1:1 in
the 12px border, so every pixel lands on one): an outline, a gilt band lit from above, the night band, a gilt
hairline and the panel's edge, with a gilt stud at each corner; `window-frame-small.svg` is the same at 8px (the
building palette). Both are written by `ui/assets/frame.mjs` from the palette's colours
(`node packages/runtime/src/ui/assets/frame.mjs`). Shared icons use a 12×12 pixel grid instead of
platform-dependent symbols.

A window's head is a lit strip with a gilt diamond before the title and a square close button; its foot a darker
band. Buttons are raised (a light top edge, a dark lip, pressed down when held): slate by default, gilt for the
primary one (`.primary`), ember for danger. Tabs inside a window are words on a line, the open one lit with the
gilt rule under it, and stay lit under the pointer. Slots are wells sunk into the paper, gold-lit under the pointer,
a gold ring round the one held; a piece of gear's slot is framed in its quality's colour (`polish.css`
`.slot.gear.q-*`, the same table as `tooltip.ts` `QUALITY_COLOR`). Tooltips are dark with a gilt edge and take
their lines' colours from the palette (`tooltip.ts` `TIP`). The HUD's toolbar and skill bar, the panel tabs and the
clock sit on dark trays; the dialogue box wears the window's frame, the speaker's name in gilt over a hairline.
A window that opens takes the focus itself (no ring appears on its close button until Tab is pressed); a
confirmation focuses its safe answer — Cancel when the action is dangerous. The focus ring is gold. An
on/off setting is a `button.ui-switch` with `aria-pressed` (a lever beside its word). The number keys drive the
toolbar or the skill bar (F, `ui/skillbar.ts`; with no active skill yet it says how to get one): the bar they drive is lit and shows its keys, the other
dims. `creator.css` and
`cover.css` compose these controls into the portrait dresser and the two-page new-game flow.
Features, clothing and colours have separate tabs; moving between the traveller and journey
pages keeps the chosen appearance, difficulty and save slot. Only starting an occupied slot
asks for overwrite confirmation.
New panels should use the shared components and the tokens rather than adding another global override or a
colour of their own. `questlog.css` owns the journal's reading layout (18px prose on a 26px line, 12px metadata).
All sizes use the bundled Fusion Pixel font declared in `styles.css`, without a font CDN.
The workshop renders the actual `QuestLog`, including long bilingual titles and objectives,
progress counts, locations, and completed/failed states.

Windows use 480/800/1120px maximum sizes, constrained by available space, with 24px outer margins
or 8px on narrow/short screens. Inventory reflows below an 880px content width; list/detail and
forms reflow below 720px. Keep item indices stable when columns change. Titles and window-level
actions remain visible while content scrolls. Tab height is measured; maps and skill trees measure
their own toolbars and preserve the point at the viewport centre during resize. Floating UI
uses the visible viewport, including its offset when the on-screen keyboard appears.

```bash
npx playwright install chromium            # once, unless using an existing Chromium
npm run test:ui                            # generates the world, then runs browser checks
```

For an existing browser, set `PLAYWRIGHT_CHROMIUM_EXECUTABLE` to its executable. The tests cover
Chinese and English at 1920×1080, 1366×768, 1024×768, 800×600, 844×390, 390×844 and 360×640,
continuous resize, font failure, nested dismissal/focus, and real game windows. The reduced
683×384 viewport also checks the layout space available at 200% zoom on a 1366×768 desktop;
it does not emulate a real browser zoom setting. Full phone gameplay controls are outside this UI change.

Visual references: [previous UI audit](figures/ui-audit/bag.jpg),
[character creation](figures/ui-system/creator-desktop.jpg),
[colour palettes](figures/ui-system/creator-palette.jpg),
[narrow character creation](figures/ui-system/creator-narrow.jpg),
[journey and saves](figures/ui-system/journey-desktop.jpg),
[current inventory](figures/ui-system/inventory-desktop.jpg),
[narrow inventory](figures/ui-system/inventory-narrow.jpg),
[narrow skill tree](figures/ui-system/skills-narrow.jpg),
[building choices](figures/ui-system/building-palette-en.png),
[the in-game journal](figures/ui-system/quest-typography-live-en.png),
and [narrow journal objectives](figures/ui-system/quest-typography-mobile-zh.png).
