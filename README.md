# Valence

The typeface of [Valence](https://github.com/ValenceOSS/Valence): a grotesk with flat terminals and tight joins.

| Family | Use |
| --- | --- |
| Valence Sans | Interfaces, headlines, text |
| Valence Semi Mono | Slab `i j l r f` like the Mono, but proportional |
| Valence Mono | Code and tables, every character 600 units wide |

All three include the Mac modifier keys ⌘ ⌥ ⌃.

Each comes in Light, Regular, Medium, SemiBold and Bold, upright and italic, as static files and as a variable font (`wght` 300–700).

[Try it in the type tester](https://valenceoss.github.io/Font/)

## Install

**Desktop.** Download `Valence-<version>-Desktop.zip` from [Releases](https://github.com/ValenceOSS/Font/releases). Install the `otf` files, or `variable` if your apps support it. Don't install both.

**Web.** Download `Valence-<version>-Web.zip` and link the stylesheet:

```html
<link rel="stylesheet" href="/fonts/valence.css">
```

```css
body { font-family: "Valence Sans", sans-serif; }
code { font-family: "Valence Mono", monospace; }
```

`valence.css` uses the variable fonts (about 50 KB each). `valence-static.css` uses one file per weight.

## OpenType features

`calt` `case` `ccmp` `dlig` `dnom` `frac` `kern` `liga` `locl` `mark` `numr` `ordn` `pnum` `rlig` `sinf` `ss01` `subs` `sups` `tnum` `zero`

- `ss01` single-storey a. In Mono, `ss02` swaps the slashed zero for a plain one.
- `calt` turns `1920x1080` into `1920×1080` (not in Mono) and centres the colon in `10:45`.
- `dlig` draws `->` `<-` `!=` `<=` `>=` as single symbols. In Mono they still take two columns.
- Mono leaves out `kern`, `liga`, `rlig`, `pnum`, `tnum` and `zero`: they would break its columns or do nothing.

## Build

The outlines are code. `sources/valence/glyphs.py` draws letters and figures, `symbols.py` and `keys.py` the rest, `build.py` spaces, kerns and assembles them.

```sh
make setup   # once
make serve   # type tester at http://localhost:4173
make build   # everything in dist/
make test
```

## Releasing

Pushing a `v1.2.3` tag builds, tests and publishes that version to [Releases](https://github.com/ValenceOSS/Font/releases), and to npm once this is set up:

1. Publish the first version by hand, as an owner of the `valenceoss` npm organisation: `make build`, `npm login`, `npm publish ./dist/web`.
2. On npmjs.com, open the package's Settings, then Trusted publishing, and choose GitHub Actions. Enter `ValenceOSS`, `Font` and `build.yml`, and allow `npm publish`.
3. Set the repository variable `NPM_PUBLISH` to `true`.
4. Push a new version tag within two days. npm drops a new trusted publisher that hasn't been used by then.

Versions with a suffix, like `v1.0.0-beta.1`, go to npm's `next` tag.

## License

[SIL Open Font License 1.1](OFL.txt)
