# Assets

To use the exact Figma logo in the header, export the **Logo Tile** component, variant **Variant2**
(Components page) from Figma as PNG at 3x or more, or as SVG, and save it here as:

- `logo-tile.png` (or `logo-tile.svg`, `logo-tile.webp`)

The app picks it up automatically (restart `npm run dev` after adding it). Without the file, it
draws a CSS version of the pink glass logo.

Note: Figma's SVG export drops the glass effect, so export PNG if you want the glass look.
