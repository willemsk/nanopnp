# Comment Mode

Comment Mode is a development plugin of the browser workbench. It freezes the window, lets you pin
comments on what is wrong, and saves them as a bundle that a coding session can act on: the
picture of the window, the same picture with your comments drawn, where each comment points in the
workbench's own terms, and what the page logged before the freeze.

It is for people developing nanopnp. It is never part of a user's workbench or the release wheel.

## Turning it on

`uv run just web` builds Comment Mode's front end and its wheel beside the workbench's. Then start
the workbench under `--dev` with Comment Mode:

```bash
uv run just comment-mode --state charged-tube
```

The recipe passes its arguments to `nanopnp gui --dev`. It runs Comment Mode beside the development
environment with `uv run --with-editable`, and sets `NANOPNP_DEV_TOOLS=1`, without which Comment
Mode registers nothing. It is never installed into the environment itself: any installed extension
makes every nanopnp process load the library's extension registrar, which the import-cost tests
forbid, and the browser tests and an ordinary session must see the workbench as a user does.

Press **Ctrl+Shift+K** (**Cmd+Shift+K** on macOS), or choose *Comment Mode* in the command palette,
to freeze the window. Press it again, **Esc**, or *Close* to return to the live workbench. You can
rebind the keys in Settings, as for any command.

## Commenting

While the window is frozen, a click on the picture pins a comment. Choose what a click pins in the
panel: *A point*, *A region* (drag a box), or *A whole view* (the view under the click). Each
comment takes a tag (`bug`, `physics`, `ux` or `polish`), a status (`pending`, `acknowledged`,
`resolved` or `dismissed`) and your words. *Move panel* moves the panel to the other side of the
window, and *Copy Markdown* copies the comments as a Markdown list.

Each comment records where it points, read from the page under the picture:

| Anchor | What it records |
|---|---|
| `view` | The view's id and kind, and what its probe reports |
| `map` | On a field map, the point's `r_nm` and `z_nm` and the layers shown |
| `field` | A form field's case path, as the workbench's refusals name it |
| `toolRow`, `item`, `region` | The tool row, the project tree's item and the part of the frame |
| `element` | The element's tag, role and label |

## The bundle

*Save* writes a capture into a session folder, and the panel closes once the write succeeds. If the
write fails, the window stays frozen with your comments, and *Retry* tries again. If you close the
window while a save is on its way, the save still completes, and the workbench tells you how it
ended. Later saves from the same browser tab under the same title add captures to the same session;
a new title starts a new session, as does a save into a session whose folder has been removed.

Bundles go to `$NANOPNP_FEEDBACK`, or else to `.nanopnp/feedback/` under the folder the server
was started from, which git ignores:

```text
.nanopnp/feedback/20261221-143000-map-key/
├── session.json            # every capture: its comments, anchors and telemetry
├── REPORT.md               # the same, to read; written again from session.json at each save
└── captures/
    ├── 01-raw.png          # the window as frozen, at the screen's pixels
    └── 01-annotated.png    # the same with the comments drawn
```

The telemetry of a capture holds the last 50 console warnings, errors and unhandled rejections, the
last 25 failed requests (without the launch token), the page's state as `window.__nanopnp.state()`
reports it (its notices say when the event stream was lost or the server restarted), the queue, the
project's name and folder, and the window's size and device pixel ratio. It never holds a field's
arrays.

## Closing a comment

```bash
uv run just resolve-feedback 20261221-143000-map-key 2.1 resolved 'fixed in 1a2b3c4'
```

This sets the status of capture 2's first comment, keeps the note with it, and writes `REPORT.md`
again.

## Cleaning up

```bash
uv run just clean-feedback --dry-run
uv run just clean-feedback
```

`just clean-feedback` removes every session, and every run of the [QA agent](../qa-agent/README.md),
except one written in the last 10 minutes.
`--older-than-days N` keeps sessions whose newest file is newer than N days, and
`--resolved-only` removes only sessions whose every comment is resolved or dismissed, and no QA run.

## Layout

| File | Purpose |
|---|---|
| `src/index.ts` | The plugin: its command and the telemetry it starts |
| `src/frozen.ts` | The frozen window, its panel, the annotated picture and the save |
| `src/anchors.ts` | Where a comment points, read from the page under the picture |
| `src/telemetry.ts` | The console messages and failed requests it keeps |
| `nanopnp_comment_mode/__init__.py` | The Python side: its registration and the write `save` |
| `nanopnp_comment_mode/bundle.py` | The bundle: its folder's guards, `session.json` and `REPORT.md` |
| `nanopnp_comment_mode/clean.py` | `just clean-feedback` |
| `nanopnp_comment_mode/resolve.py` | `just resolve-feedback` |

The front end imports the types of the workbench's own `web/src/workbench-api.d.ts`, so it follows
the interface as it changes. The tests are `tests/tier1/gui/test_gui_comment_mode_side.py`, which
reads the package from this folder, and `tests/gui/frame/test_gui_comment_mode.py`, which installs
the wheel for its own server.
