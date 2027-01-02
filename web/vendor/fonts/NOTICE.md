# The fonts of the workbench

`InterVariable.woff2`, `JetBrainsMono-Regular.woff2`, `JetBrainsMono-Medium.woff2` and
`newsreader-latin-wght-normal.woff2` are the faces that the workbench draws its text in, so that it draws alike on
every machine and with no network (WB-21; `web/fonts.css` names each). They are under the SIL Open Font License 1.1,
redistributed **unmodified** and loaded at run time as separate files, each with its licence text beside it. Nothing in
nanopnp is linked against them, and the nanopnp library remains BSD-3-Clause (`SPECIFICATION.md` CON-09 and its NOTE
on a font).

| | |
|---|---|
| Inter | npm `inter-ui` 4.1.1 (OFL-1.1, `LICENSE.inter`) |
| Tarball | <https://registry.npmjs.org/inter-ui/-/inter-ui-4.1.1.tgz> |
| Integrity | `sha512-451h0J29HyOmA+JXgSi/6M12tL7ZCZ8arYKZUXiOXTJpJbAKqJvFh3k5SiV3x7tKe0C0KyrKUUiQIvvZ2PQDcA==` (npm `dist.integrity`) |
| `InterVariable.woff2` | `package/variable/InterVariable.woff2` of that tarball, byte for byte; sha256 `693b77d4f32ee9b8bfc995589b5fad5e99adf2832738661f5402f9978429a8e3` |
| JetBrains Mono | release 2.304 of `JetBrains/JetBrainsMono` (OFL-1.1, `LICENSE.jetbrains-mono`) |
| Archive | <https://github.com/JetBrains/JetBrainsMono/releases/download/v2.304/JetBrainsMono-2.304.zip> |
| Archive's sha256 | `6f6376c6ed2960ea8a963cd7387ec9d76e3f629125bc33d1fdcd7eb7012f7bbf` |
| `JetBrainsMono-Regular.woff2` | `fonts/webfonts/` of that archive, byte for byte; sha256 `a9cb1cd82332b23a47e3a1239d25d13c86d16c4220695e34b243effa999f45f2` |
| `JetBrainsMono-Medium.woff2` | `fonts/webfonts/` of that archive, byte for byte; sha256 `086c48dfbea9ddaff1320f7e09399b8e2924e88ce67453721255db3bdbb5a353` |
| Newsreader | npm `@fontsource-variable/newsreader` 6.0.3 (OFL-1.1, `LICENSE.newsreader`) |
| Tarball | <https://registry.npmjs.org/@fontsource-variable/newsreader/-/newsreader-6.0.3.tgz> |
| Integrity | `sha512-Fnlorab32O2xWW3mfOSOHkgKdWSNQiXZmtFu6gSnStET/n8AdLNe0VV7SJOj84xpqExI7WJj33VZlrgkv3IO9A==` (npm `dist.integrity`) |
| `newsreader-latin-wght-normal.woff2` | `package/files/newsreader-latin-wght-normal.woff2` of that tarball, byte for byte; sha256 `d04b5b6a934494e5edf6cc6a4fcf32bb2bdd62d7fe9d0c798e09c0184fcb8f29` |

`LICENSE.inter`, `LICENSE.jetbrains-mono` and `LICENSE.newsreader` are the packages' own licence files: Inter's
`LICENSE.txt`, JetBrains Mono's `OFL.txt` and Newsreader's `LICENSE`. Newsreader's Latin file holds no Greek, which a
browser draws in the next face of the token's list.

## Refreshing it

1. Download the new release and check a tarball's SHA-512 against the registry's `dist.integrity`.
2. Copy the files named above here, unmodified, each with its licence text.
3. Update the table above and the row of each font in `src/nanopnp/THIRD-PARTY-LICENSES.md`. The Tier-1 test
   `test_con09_the_vendored_libraries_are_unmodified` fails until the recorded sha256 values match the files.
