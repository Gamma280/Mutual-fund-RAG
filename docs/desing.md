Design System Specification: The Lucid Ledger
1. Overview & Creative North Star
The objective of this design system is to transcend the "utility-only" nature of fintech and move into the realm of The Lucid Ledger. This Creative North Star defines an aesthetic where financial data isn't just displayed—it is curated.
We are moving away from the rigid, boxed-in layouts of traditional banking apps. Instead, we embrace a high-end editorial approach characterized by Organic Precision. This involves intentional asymmetry, generous white space, and a rejection of structural lines in favor of tonal depth. The result is an interface that feels as trustworthy as a bank vault but as fluid and modern as a premium digital concierge.
2. Colors & Surface Architecture
The color palette is anchored by the vibrant 'Groww Green,' but its power is derived from the sophisticated neutral layers surrounding it.
The "No-Line" Rule
Explicit Instruction: Designers are prohibited from using 1px solid borders to define sections or containers. Separation must be achieved through background color shifts.
Use `surface` (#f7f9fb) as your base canvas.
Use `surface_container_low` (#f2f4f6) for secondary content areas.
Use `surface_container_lowest` (#ffffff) for primary interactive cards.
This creates a "Paper-on-Stone" effect that feels tactile and premium.
Surface Hierarchy & Nesting
Treat the UI as a series of physical layers. A typical layout should follow this nesting logic:
Level 0 (Canvas): `surface`
Level 1 (Sectioning): `surface_container` or `surface_container_low`
Level 2 (Active Element): `surface_container_lowest` (White)
The "Glass & Gradient" Rule
To elevate the "Groww Green" beyond a flat brand color:
CTAs: Use a subtle linear gradient from `primary` (#006c4f) to `primary_container` (#00D09C) at a 135-degree angle. This adds "soul" and dimensionality.
Floating Elements: For chat overlays or navigation bars, use `surface_container_lowest` with 80% opacity and a `24px` backdrop blur (Glassmorphism). This ensures the UI feels integrated into the user's data landscape.
---
3. Typography: Editorial Authority
We utilize Inter not as a system font, but as a technical instrument. The hierarchy is designed to make complex financial figures legible at a glance while maintaining an authoritative tone.
Display & Headline: Use `display-md` and `headline-lg` for portfolio balances. These should be high-contrast (`on_surface`) to command attention.
The Technical Label: Use `label-md` and `label-sm` for ticker symbols and data timestamps. These should use `on_surface_variant` to recede slightly, allowing the primary numbers to shine.
Clarity over Density: Never sacrifice line height for data density. Financial information requires "breathing room" to prevent cognitive overload.
---
4. Elevation & Depth
In this design system, depth is a tool for focus, not just decoration.
Tonal Layering: Avoid shadows for static cards. A `surface_container_lowest` card sitting on a `surface_container` background provides enough "soft lift" for the eye to recognize a container.
Ambient Shadows: When an element must float (e.g., a "Buy" button or a Modal), use an extra-diffused shadow:
Offset: 0px 8px | Blur: 24px | Color: `on_surface` at 6% opacity.
The "Ghost Border" Fallback: If a layout feels too bled-together for accessibility, use a "Ghost Border": `outline_variant` (#bacac1) at 15% opacity. Never use 100% opaque borders.
---
5. Components & Interaction Patterns
Buttons
Primary: Gradient of `primary` to `primary_container`. Roundedness: `full` (9999px) for high-action "Buy" or "Invest" buttons to signify fluidity.
Secondary: `secondary_container` background with `on_secondary_container` text. Roundedness: `md` (0.75rem).
Chat Interface (Fintech Context)
User Bubbles: `primary_container` with `on_primary_container` text. Use `xl` (1.5rem) corner radius, with the bottom-right corner at `sm` (0.25rem) to point to the user.
Assistant/Agent Bubbles: `surface_container_highest` with `on_surface` text.
Input Field: Glassmorphic (`surface_container_lowest` at 80% opacity + blur) floating at the bottom of the screen.
Financial Cards & Lists
The Divider Prohibition: Do not use horizontal rules (`<hr>`). Use `1.5rem` of vertical whitespace or a 2px vertical accent bar using `primary` on the left edge of a list item to indicate selection/focus.
Data Visualization: Use `tertiary` (#934b07) for "Watchlist" or "Pending" states and `error` (#ba1a1a) for negative market movements, ensuring high contrast against the `surface` background.
---
6. Do's and Don'ts
Do:
Embrace Asymmetry: Align primary labels to the left and data points to the right, but allow the "Groww Green" accents to sit off-center to guide the eye.
Use Intentional Radii: Use `xl` (1.5rem) for large container cards and `md` (0.75rem) for nested elements like input fields.
Prioritize Type Scale: If a screen feels cluttered, increase the size of the headline and reduce the opacity of the subtext rather than adding a box around it.
Don't:
No Pure Blacks: Never use #000000. Use `on_surface` (#191c1e) for deep contrast.
No Heavy Shadows: If the shadow is clearly visible as a "dark smudge," it is too heavy. It should feel like a soft glow.
No Out-of-the-Box Grids: Avoid the "3-column card row" default. Try overlapping a card 20px over a section header to create an editorial, layered look.