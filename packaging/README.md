# @valenceoss/font

Valence Sans, Semi Mono and Mono as WOFF2 web fonts. Light to Bold, upright and italic.

```sh
npm install @valenceoss/font
```

```js
import "@valenceoss/font"; // variable fonts, about 50 KB per file used
```

```css
body { font-family: "Valence Sans", sans-serif; }
code { font-family: "Valence Mono", monospace; }
```

The third family is `"Valence Semi Mono"`. Import `@valenceoss/font/valence-static.css` instead for one file per weight.

The `otf` folder has the static desktop fonts, for design tools, PDF and image rendering, or installing by hand: `@valenceoss/font/otf/ValenceSans-Regular.otf`.

Without a bundler, load it from a CDN and pin the version:

```html
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/@valenceoss/font@VERSION/valence.css">
```

[Type tester](https://valenceoss.github.io/Font/) · [Desktop fonts and source](https://github.com/ValenceOSS/Font) · SIL Open Font License 1.1
