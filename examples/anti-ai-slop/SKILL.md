---
name: anti-ai-slop
description: Audits, builds, and refines web and application interfaces to remove generic AI-generated visual and interaction patterns while preserving product identity, usability, accessibility, truthful information, and conversion goals. Use when creating, reviewing, polishing, or redesigning a UI that feels generic, cluttered, misleading, or AI-generated.
license: MIT
compatibility: Works with Brilliant and coding agents supporting the Agent Skills SKILL.md format. Adapt examples to the project's existing stack and design system.
metadata:
  author: ginozza
  project: brilliant
  version: "1.0.0"
  inspiration: "How to unslop your UI, parts 1–3 — Gökhan Kurt (@gkurttech)"
---

# Anti-AI Slop

## Mission

Make interfaces feel designed by a thoughtful product team, not assembled from the statistical average of popular SaaS screenshots.

Remove visual noise, invented content, generic decoration, inconsistent interaction patterns, and careless implementation. Preserve the product's character, useful information, real functionality, accessibility, and business goals.

**Anti-slop is not anti-design.** Do not turn every product into a monochrome dashboard, remove all personality, or apply minimalism mechanically. A vivid, playful, expressive interface can be excellent when its choices are intentional and coherent.

## Non-negotiable rules

1. Inspect before editing. Read the relevant code, framework, routes, shared components, tokens, and conventions. Inspect the rendered UI when browser or screenshot tooling is available.
2. Audit before redesign. Report concrete findings with locations, evidence, severity, and proposed fixes.
3. Preserve functionality and information. Never remove features, actions, prices, deadlines, limits, warnings, legal text, accessibility affordances, or conversion-critical content merely to make a screen cleaner.
4. Prefer subtraction to decoration. Remove unsupported UI before adding visual treatment.
5. Reuse the existing design system. Do not introduce a second visual language.
6. Never invent evidence: user counts, ratings, activity, testimonials, progress, availability, live status, analytics, or social proof.
7. Every visual choice needs a reason. Color, borders, shadows, animation, badges, icons, and helper text must communicate something or support a deliberate brand concept.
8. Keep changes scoped to the requested screen or flow.
9. Verify responsive layouts, keyboard use, loading states, errors, empty states, and changed controls.
10. Be honest about uncertainty and verification limits.

## Workflow

### 1. Understand the product

Establish what the product does, who uses it, the primary task, product tone and identity, the most important action, important information, existing design tokens, responsive breakpoints, and accessibility requirements. Infer from the repository; do not invent a brand personality.

### 2. Audit the interface

Record each issue with location (route/component/element), concrete finding, relevant rule, impact, proposed fix, and preservation/testing risk.

Severity:
- **P0 — Trust/correctness:** fabricated data, misleading live state, broken actions, hidden fees.
- **P1 — Usability/accessibility:** inaccessible controls, nested modal traps, layout shift, tiny targets, missing focus.
- **P2 — Visual slop:** generic gradients, decorative clutter, inconsistent typography, meaningless badges.
- **P3 — Polish:** minor spacing, alignment, copy, or motion refinements.

If the screen is already strong, say so. Recommend only a few high-value refinements.

### 3. Establish a design direction

Before implementation, define:
- **Character:** what makes this product recognizable.
- **Hierarchy:** what should be noticed first, second, and third.
- **Color:** base palette, semantic colors, intentional accent.
- **Typography:** roles and restrained type scale.
- **Signature detail:** one distinctive, product-relevant detail if appropriate.
- **Constraints:** what must not change.

The direction must come from users, domain, content, and brand—not generic instructions such as "modern", "premium", or "beautiful".

### 4. Fix in passes

1. Correct misleading or fabricated information.
2. Remove redundant copy and decoration.
3. Fix layout stability, interactions, and accessibility.
4. Normalize spacing, typography, and component behavior.
5. Refine color, borders, shadows, icons, and imagery.
6. Add motion only when it explains state or feedback.
7. Re-check the complete flow at mobile and desktop widths.

### 5. Verify and report

Run relevant tests, lint, type checks, and build. Open changed screens at mobile and desktop when possible. Test changed controls with pointer and keyboard. Check loading, empty, error, disabled, success, and destructive states. Confirm no important information or behavior was lost. Never claim visual QA passed if browser verification was unavailable.

---

# Rules and examples

Every rule has a BAD and GOOD example. These are original illustrative examples that operationalize the principles; they are not verbatim transcripts or screenshots from the source videos.

## A. Visual language and styling

### 1. Remove meaningless colored side stripes

A colored vertical bar attached to every card or row is not a design system. Use color only when it carries semantic meaning, and never make color the only way to convey that meaning.

**BAD**
```html
<div class="card">
  <span class="left-accent left-accent--purple"></span>
  <h3>Monthly revenue</h3><p>$12,400</p>
</div>
```

**GOOD**
```html
<section class="metric">
  <h3>Monthly revenue</h3><p>$12,400</p>
</section>
```

If a stripe represents a real state (such as overdue), communicate that state in text too.

### 2. Avoid generic purple/blue gradients

Do not default to purple-to-blue or violet-to-pink gradients for backgrounds, cards, buttons, active navigation, or text. Use the product palette and mostly solid surfaces. A gradient is valid when it is a deliberate, brand-specific choice.

**BAD**
```css
.hero { background: linear-gradient(135deg, #7c3aed, #2563eb); }
```

**GOOD**
```css
.hero { background: var(--surface-primary); color: var(--text-primary); }
```

### 3. Remove gratuitous glows and colored shadows

Glows, neon edges, blurred color clouds, and luminous pills do not replace hierarchy. Use restrained elevation only to distinguish layers.

**BAD**
```css
.search { box-shadow: 0 0 36px rgba(139, 92, 246, .65); }
```

**GOOD**
```css
.search {
  border: 1px solid var(--border-default);
  box-shadow: var(--shadow-sm);
}
```

### 4. Do not use emoji as interface icons

Emoji have inconsistent rendering, weight, baseline, and style. Use the project's icon library. If no icon is needed, use none.

**BAD**
```jsx
<button>🚀 Launch project</button>
<div>💳 Billing</div>
```

**GOOD**
```jsx
<button><RocketIcon aria-hidden="true" /> Launch project</button>
<div><CreditCardIcon aria-hidden="true" /> Billing</div>
```

### 5. Avoid decorative sparkle icons and AI clichés

Do not sprinkle sparkles, stars, magic wands, or ✨ across ordinary actions, headings, badges, and labels. Use an AI-related icon only when it identifies a genuine AI feature and matches the product's icon language.

**BAD**
```jsx
<h2>✨ Your workspace</h2>
<button>✨ Improve with AI</button>
<span>New ✨</span>
```

**GOOD**
```jsx
<h2>Your workspace</h2>
<button>Improve with AI</button>
```

### 6. Avoid nested borders and excessive containers

Do not wrap a card in a bordered panel and then wrap its content in more bordered panels unless the layers represent real structural grouping. Prefer spacing and subtle surface contrast.

**BAD**
```html
<div class="bordered-card"><div class="bordered-panel">
  <div class="bordered-panel"><p>Account details</p></div>
</div></div>
```

**GOOD**
```html
<section class="card">
  <h2>Account details</h2>
  <div class="account-fields">...</div>
</section>
```

### 7. Avoid rainbow charts and arbitrary color variety

Do not give every bar, category, or data point a different saturated color by default. Use a restrained palette; reserve distinct colors for categories that must be compared or meaningful states.

**BAD**
```js
const colors = ["#8b5cf6", "#ec4899", "#06b6d4", "#f59e0b", "#22c55e"];
```

**GOOD**
```js
const seriesColor = "var(--chart-series-primary)";
const comparisonColor = "var(--chart-series-secondary)";
```

Preserve meaningful categorical distinctions and legibility.

### 8. Do not make every element a pill

Use fully rounded shapes for components whose convention calls for them, not as the universal shape for cards, buttons, inputs, tabs, and containers.

**BAD**
```css
* { border-radius: 9999px; }
```

**GOOD**
```css
:root {
  --radius-control: 0.5rem;
  --radius-card: 0.75rem;
  --radius-pill: 9999px;
}
```

### 9. Avoid excessive uppercase micro-labels

Do not place a tiny uppercase eyebrow above every heading or turn ordinary labels into widely tracked all-caps text. Use sentence case and clear hierarchy. Preserve genuine conventions such as short codes or established wordmarks.

**BAD**
```html
<p class="eyebrow">YOUR PERSONAL DASHBOARD</p>
<h1>WELCOME BACK</h1>
```

**GOOD**
```html
<h1>Your dashboard</h1>
```

### 10. Avoid using the heaviest font weight everywhere

Use weight to create hierarchy, not visual shouting.

**BAD**
```css
h1, h2, h3, p, button, strong { font-weight: 900; }
```

**GOOD**
```css
h1 { font-weight: 650; }
h2 { font-weight: 600; }
body { font-weight: 400; }
.label { font-weight: 500; }
```

### 11. Limit the type scale

Avoid arbitrary font sizes chosen independently for each component. Define a small, coherent scale and reuse it.

**BAD**
```css
.title { font-size: 19px; }
.value { font-size: 27px; }
.caption { font-size: 11px; }
.note { font-size: 13px; }
```

**GOOD**
```css
:root {
  --text-sm: 0.875rem;
  --text-base: 1rem;
  --text-lg: 1.25rem;
  --text-xl: 1.75rem;
}
```

Accessibility needs may require additional sizes; consistency matters more than an arbitrary count.

## B. Copy and content

### 12. Delete redundant helper text

Remove text that repeats a heading, label, placeholder, or obvious button action. Keep information that changes a decision: formats, constraints, prices, limits, deadlines, consequences, privacy implications, and irreversible effects.

**BAD**
```html
<label for="email">Email address</label>
<p>Enter your email address in the field below.</p>
<input id="email" type="email">
<button>Continue</button>
<p>Click Continue to proceed to the next step.</p>
```

**GOOD**
```html
<label for="email">Email address</label>
<input id="email" type="email" autocomplete="email">
<button>Continue</button>
<p>We'll send a sign-in link. It expires in 15 minutes.</p>
```

### 13. Use plain, specific language instead of AI marketing copy

Avoid generic slogans, grand claims, forced enthusiasm, and vague labels. Name the object, result, or action in users' language.

**BAD**
```text
Unlock your productivity potential.
Transform your workflow and make magic happen!
Your financial journey starts here.
```

**GOOD**
```text
Projects
Create project
Monthly spending
```

Do not remove persuasive copy when it communicates a real, substantiated value proposition. Make it concrete and credible.

### 14. Remove unnecessary punctuation and symbols

Do not decorate headings and ordinary sentences with repeated exclamation marks, arrows, slashes, or ornamental symbols.

**BAD**
```text
YOUR NEXT BIG THING — START HERE!!!
Create / Manage / Grow →
```

**GOOD**
```text
Start a project
Create, manage, and grow your workspace.
```

Do not ban punctuation mechanically; use it when it clarifies meaning.

### 15. Write action-specific button labels

Avoid generic labels such as "Submit", "Confirm", "OK", or "Continue" when the actual action can be named.

**BAD**
```html
<button>Submit</button>
<button>Confirm</button>
```

**GOOD**
```html
<button>Generate report</button>
<button>Delete project</button>
```

For destructive actions, pair a clear label with appropriate context and confirmation.

### 16. Avoid generic AI vocabulary

Avoid default AI-marketing words such as "revolutionize", "unlock", "seamless", "supercharge", "magic", "next-generation", and "effortless" when they say nothing concrete. Avoid calling every feature "AI-powered".

**BAD**
```text
Unlock a seamless, next-generation experience.
Supercharge your workflow with intelligent magic.
```

**GOOD**
```text
Summarize a project brief and extract its open decisions.
Compare two document versions and highlight changed clauses.
```

These words are not banned; use them only when they express a specific, accurate promise.

## C. Data, trust, and status

### 17. Never invent numbers, ratings, or social proof

Do not fill empty space with made-up user counts, revenue, ratings, testimonials, percentage growth, activity, or popularity metrics. Omit unavailable metrics or state honestly that they are unavailable.

**BAD**
```jsx
<Metric label="Loved by users" value="10,000+" />
<Metric label="Satisfaction" value="4.9/5" />
```

**GOOD**
```jsx
{verifiedMetrics.length
  ? <Metrics items={verifiedMetrics} />
  : <p>Usage metrics are not available yet.</p>}
```

Never turn missing data into zero unless zero is the actual measured value.

### 18. Do not show fake live indicators

A pulsing green dot or "LIVE" badge is a factual claim. Show it only when the underlying system is genuinely live and updated from a real source.

**BAD**
```html
<span class="live-dot"></span><span>Live</span>
```

**GOOD**
```html
<span class="status">Last updated 10:42</span>
```

When a stream is truly active, provide an accurate accessible label. Animation alone must not communicate state.

### 19. Use badges only for exceptions

Normal states can be plain text. Reserve high-attention badges for exceptional states that require action or are meaningfully different.

**BAD**
```html
<li>Invoice 102 <span class="badge">Paid</span></li>
<li>Invoice 103 <span class="badge">Paid</span></li>
<li>Invoice 104 <span class="badge">Paid</span></li>
<li>Invoice 105 <span class="badge">Overdue</span></li>
```

**GOOD**
```html
<li>Invoice 102 <span>Paid</span></li>
<li>Invoice 103 <span>Paid</span></li>
<li>Invoice 104 <span>Paid</span></li>
<li>Invoice 105 <span class="badge badge--warning">Overdue</span></li>
```

Reduce visual emphasis, not information.

## D. Interaction and behavior

### 20. Avoid dialog-on-dialog flows

Do not open a modal from inside another modal as the default pattern. Prefer inline expansion, another field in the current form, or a dedicated page. Use a confirmation dialog only when consequential and genuinely necessary.

**BAD**
```text
New order dialog -> Add customer dialog -> Confirm customer dialog
```

**GOOD**
```text
New order dialog -> Expand inline "New customer" section -> Save order
```

Preserve focus management, Escape behavior, focus restoration, and screen-reader announcements.

### 21. Prevent layout shift

Reserve space for images, embeds, charts, and async content. Provide intrinsic dimensions or aspect ratios so controls do not jump after late loading.

**BAD**
```html
<img src="/product.jpg" alt="Product">
```

**GOOD**
```html
<img src="/product.jpg" width="1200" height="800"
     alt="Product" loading="lazy">
```

```css
.product-image {
  width: 100%;
  aspect-ratio: 3 / 2;
  object-fit: cover;
}
```

Use dimensions that match the actual asset.

### 22. Make list rows easy to activate

If a row represents one navigable item, make its primary link's hit area cover the row. Preserve a single semantic link; do not make the whole row an inaccessible clickable container.

**BAD**
```html
<div class="row">
  <span>Order #1042</span><span>Paid</span>
  <a href="/orders/1042">View</a>
</div>
```

**GOOD**
```html
<div class="row">
  <a class="row-link" href="/orders/1042">
    <span>Order #1042</span><span>Paid</span>
    <span class="visually-hidden">View order</span>
  </a>
</div>
```

The primary action must be keyboard reachable with visible focus. Keep independent controls separate and avoid overlapping hit targets. A stretched-link pattern must not obstruct text selection or nested controls.

### 23. Use one skeleton per loading transition

Do not show multiple different skeleton layouts for the same content. Use one placeholder resembling the final content, then replace it once.

**BAD**
```text
Spinner -> grey placeholder cards -> grey placeholder rows -> actual table
```

**GOOD**
```text
Table-shaped skeleton -> actual table
```

For brief waits, a simple progress indicator may be better. Respect reduced-motion preferences.

### 24. Use consistent controls for the same job

The same interaction should not be a dropdown on one screen, custom chips on another, and a modal picker on a third without a meaningful reason. Reuse shared components and conventions.

**BAD**
```text
Screen A: date range dropdown
Screen B: custom pill buttons
Screen C: modal picker
```

**GOOD**
```text
All screens: shared DateRangePicker
Exception: a platform or task constraint justifies a different interaction.
```

### 25. Keep scrollbars unobtrusive without hiding them

Avoid thick custom scrollbars that consume space or dominate. Prefer platform defaults unless there is a tested reason to customize. Never hide scrollbars so users cannot discover scrollability.

**BAD**
```css
*::-webkit-scrollbar { width: 18px; background: hotpink; }
```

**GOOD**
```css
.scroll-region {
  overflow: auto;
  scrollbar-width: thin;
}
```

Ensure scroll regions work with keyboard, touch, and assistive technologies.

## E. Product judgment and conversion

### 26. Research established products before inventing common flows

For familiar, high-stakes patterns—checkout, authentication, settings, navigation, tables, filters—inspect at least three reputable products or established design-system examples when practical. Compare task sequence and hierarchy. Adapt, do not copy their branding.

**BAD**
```text
"Build a checkout. Make it modern."
-> Invent a layout from generic patterns.
```

**GOOD**
```text
Inspect three established checkout patterns.
Identify where users see items, fees, total, delivery terms, and payment action.
Adapt the strongest task flow to this product.
```

For checkout, show total cost next to the action that charges the user and early enough to prevent surprise. Preserve taxes, fees, shipping, recurring terms, and cancellation details.

### 27. Keep purchase actions visible and unambiguous

Do not weaken a conversion-critical action in the name of minimalism. A product page may repeat its primary purchase CTA at meaningful points on a long page.

**BAD**
```text
Many decorative badges, competing buttons, price separated from CTA,
and final purchase action hidden at the bottom.
```

**GOOD**
```text
Clear product value and price.
One visually dominant purchase action.
Repeat the same purchase action only where it helps a long-page flow.
Fees, delivery, returns, and recurring terms remain visible.
```

A restrained interface does not mean hiding the business's primary action.

### 28. Do not let decoration outrank content

Do not add cards, stat tiles, pills, labels, or chart panels merely to fill space. Organize the page around the user's task and real content.

**BAD**
```text
Welcome card + invented stats + decorative activity panel
+ redundant filter pills + actual task list below the fold.
```

**GOOD**
```text
Concise page title + verified summary if useful
+ task list visible immediately + filters only when they help.
```

## F. Imagery and visual assets

### 29. Do not use fake or unrelated photos

A photo should represent the actual product, place, person, or context. Do not use generic stock-like AI imagery to make a page appear finished. Never depict a specific real product with an inaccurate generated substitute.

**BAD**
```text
A restaurant page uses an unrelated AI-generated luxury dining room.
A product page shows a fabricated product photo unlike the item sold.
```

**GOOD**
```text
Use a verified photo of the actual restaurant or product.
If none exists, use a deliberate neutral placeholder or omit the image.
```

Generated imagery is illustrative, not documentary. Label it when users could mistake it for a real person, product, place, or result.

### 30. Use visual assets with a reason

Do not add glossy blobs, floating abstract shapes, random illustrations, or decorative 3D objects just because a hero feels empty. An image should explain the product, establish relevant atmosphere, or help users understand a task.

**BAD**
```text
A finance dashboard hero contains a giant glossy purple sphere
unrelated to finance or the product.
```

**GOOD**
```text
The finance dashboard uses a readable spending visualization
that helps users understand cash flow.
```

---

# Decision rules and exceptions

## Do not mistake deliberate design for slop

Before removing an element, ask:
- Does it communicate a real state, hierarchy, category, or brand identity?
- Does it improve task completion, recognition, comprehension, or trust?
- Is it part of a coherent system?
- Would removing it make the interface less usable or less distinctive?

If yes, keep it or propose a more restrained implementation.

## Preserve critical information

Never delete or hide prices, taxes, fees, totals, discounts, payment terms, deadlines, time zones, limits, formats, eligibility, warnings, destructive consequences, legal disclosures, accessibility labels, keyboard focus, error messages, validation feedback, product differentiators, or substantiated proof.

## Preserve meaningful color and repetition

Color may be prominent for semantic status, data visualization, brand identity, campaign emphasis, primary conversion, selection, focus, and feedback. Use a non-color cue where color conveys important information.

Repeated actions can help on long commerce pages. Repeated badges, labels, decorative icons, and redundant helper copy usually do not. Judge by user intent, not blanket bans.

## Preserve personality

A playful product can use expressive type, illustrations, unusual layouts, vivid color, or motion. Require coherence, accessibility, and relevance—not visual austerity.

---

# Output format

For audit-only requests, do not edit files. Return:

1. **Overall assessment** — one paragraph.
2. **Findings** — severity, location, issue, impact, and correction.
3. **Preserve list** — important content, features, and visual choices that should remain.
4. **Design direction** — concise proposed direction.
5. **Approval request** — ask before substantial subjective redesigns.

For implementation requests, report:

1. What changed and why.
2. What was deliberately preserved.
3. Files/components modified.
4. Tests and visual checks performed.
5. Remaining issues or verification limits.

When intent is ambiguous between audit and implementation, audit first and request approval before substantial changes.

# Final quality gate

- [ ] UI reflects the product's identity, not a generic SaaS template.
- [ ] No fabricated metrics, ratings, testimonials, activity, or live states remain.
- [ ] Every color, badge, icon, border, shadow, animation, and image has a purpose.
- [ ] Redundant helper copy, slogans, and vague action labels are removed.
- [ ] Typography and spacing follow a coherent system.
- [ ] Dialogs and overlays do not create unnecessary nesting.
- [ ] Content does not jump when images or async data load.
- [ ] Loading placeholders match final content and do not chain unnecessarily.
- [ ] Primary row actions have usable hit areas and visible keyboard focus.
- [ ] Common flows follow researched, user-appropriate conventions.
- [ ] Prices, fees, deadlines, warnings, and essential content are preserved.
- [ ] Primary conversion actions remain clear and discoverable.
- [ ] Mobile and desktop layouts have been checked.
- [ ] Changed interactions work with keyboard and pointer.
- [ ] Existing project tokens and components are reused.
- [ ] Tests/build/lint were run where available; results are reported honestly.

# Source and attribution

This is an original synthesis and implementation guide inspired by Gökhan Kurt's public UI critique series:

- [How to unslop your UI, part 1](https://x.com/gkurttech/status/2136014514784989589)
- [How to unslop your UI, part 2](https://x.com/gkurttech/status/2136422260567314558)
- [How to unslop your UI, part 3](https://x.com/gkurttech/status/2137095387035128179)

BAD/GOOD code and text examples are newly written illustrations, not verbatim reproductions or screenshots from the videos. This skill is not authored or endorsed by Gökhan Kurt.

Format follows the [Agent Skills specification](https://agentskills.io/specification). Brilliant's local skill management conventions are documented in [docs/skills/README.md](../../docs/skills/README.md).
