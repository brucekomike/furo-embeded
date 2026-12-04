# ebook and pdf rendering

this template is built around [furo](https://pradyunsg.me/furo/) for html, but sphinx can also emit **epub** and **latex** (for **pdf**). non-interactive ebook readers and printed pdfs do not run javascript and do not load furo's html theme.

## building

````{tab} epub
```sh
make epub
```
output lands in `build/epub/`.
````

````{tab} pdf (latex)
```sh
make latexpdf
```
requires a TeX toolchain (`pdflatex` / `xelatex` / `latexmk`) installed on the build machine. to generate only the `.tex` sources without compiling a pdf:
```sh
make latex
```
````

## what this template does automatically

- **html footer block**: `_templates/page.html` wraps `.footer-contribute` in `{%- if builder != 'epub' -%}` so the web footer links are omitted from epub output (latex ignores html templates entirely).
- **html-only stylesheets and scripts**: `conf.py` sets `epub_exclude_files = ['search.html']` and strips `footer.css`, `version-language-selector.css`, `print-expand.css`, and `print-expand.js` in `setup(app)` so web-only assets and the search page are not pulled into epub builds.
- **epub3 version metadata**: `conf.py` sets `version = release` so the epub3 builder does not warn on an empty `version`.
- **static / template directories**: `_static/**` and `_templates/**` are listed in `exclude_patterns` so `source_suffix = {'': 'markdown'}` does not treat `.svg` or `.css` files as source documents during `latex` or `epub` builds.
- **automatic widget expansion (epub & latex)**: `ExpandInteractiveWidgetsTransform` in `conf.py` rewrites `{dropdown}`, `{tab-set}`, `{tab}`, and `{card-carousel}` into expanded `note` admonitions (and stacked cards) for `epub` and `latex` builds — no `{only}` duplication required.
- **print-to-pdf expansion (html)**: `_static/print-expand.css` (`@media print`) and `_static/print-expand.js` (`beforeprint` / `afterprint`) expand tabs, carousels, and `<details>` dropdowns when printing the html site to pdf in a browser or headless chromium.

## workarounds for web-only widgets

interactive widgets degrade or break when javascript, hover states, or css grid/radio hacks are unavailable.

### conditional blocks with `{only}`

when a page needs an interactive widget on the web and a clean static fallback in ebooks, split them with Sphinx's `{only}` directive:

``````md
`````{only} html
````{tab-set}
```{tab-item} macOS
`brew install graphviz`
```
```{tab-item} Debian / Ubuntu
`apt install graphviz`
```
````
`````

`````{only} not html
- **macOS**: `brew install graphviz`
- **Debian / Ubuntu**: `apt install graphviz`
`````
``````

### widget-by-widget guide

| widget / feature | behaviour in epub / pdf | workaround |
|---|---|---|
| **tabs** (`{tab}`, `{tab-set}`) | epub strips js (`design-tabs.js`) and most readers ignore `<input type="radio">` toggles; `sphinx-design` also emits unclosed `<input>` tags that fail strict epub3 xml checks. latex flattens tabs into sequential headings. | wrap tabs in `{only} html` and provide a plain list or subsections inside `{only} not html`, or avoid tabs in ebook-targeted chapters. |
| **dropdowns** (`{dropdown}`) | pdf renders them always open without collapse; many e-readers ignore `<details>` toggling (hiding content if `:open:` is omitted). `:animate:` has no effect. | add `:open:` if the content must stay readable in epub, or use a standard admonition (`{note}`, `{tip}`). |
| **card carousel** (`{card-carousel}`) | horizontal scrolling does not exist in pdf or paginated e-readers; cards stack vertically. | use plain paragraphs, lists, or `{only} html` for carousels. |
| **copy button** (`sphinx_copybutton`) | pure javascript; non-functional in epub and absent in pdf. | no action needed — it degrades silently, though prose should not rely on "click the copy icon". |
| **buttons, clickable cards & tooltips** | `:tooltip:` and hover states are lost. in latex, `{card}` with `:link:` does not make the whole box clickable. | keep link text explicit rather than relying on button styling or hover tooltips. |
| **responsive grids** (`{grid}`) | multi-column css grids break on narrow e-ink screens and have no styling in latex. | reserve `{grid}` for web landing pages inside `{only} html`, or use single-column flow. |
| **math** (`$...$`, `$$...$$`, `{math}`) | `sphinx.ext.mathjax` is html-only; epub shows raw latex unless pre-rendered. latex/pdf renders math natively. | for epub with math, enable `sphinx.ext.imgmath` (`imgmath_image_format = 'svg'`, requires `latex` + `dvisvgm`). see [math](../extensions/math.md). |
| **diagrams** (mermaid vs graphviz) | `sphinxcontrib.mermaid` renders via cdn js in the browser and will not appear in epub/pdf without build-time pre-rendering (`mermaid-cli`). | prefer `sphinx.ext.graphviz` (`graphviz_output_format = 'svg'`) which renders static images at build time for all outputs. |
| **remote images** | external image urls (e.g. avatar urls in `{article-info}`) fail in offline builds and cannot be embedded reliably. | store images locally under `_static/`. |
