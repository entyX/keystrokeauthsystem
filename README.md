# Keystroke Auth System

Streamlit front end for a keystroke-dynamics authentication simulator — the UI
shell for the CMU keystroke benchmark project.

**This is the front end only.** No dataset is loaded, no model is trained, no
score is computed. Every value on screen comes from `ui/placeholder.py`, and
every control is inert: sliders move, tabs switch, buttons click, and nothing
downstream happens.

## Run

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Layout

```
app.py                 page config, sidebar, routing
.streamlit/config.toml Streamlit's own light and dark themes
assets/styles.css      the console theme — structure + dark tokens
assets/light.css       light token overrides, appended when Light is selected
ui/theme.py            palettes per mode, CSS injection, Altair chart theme
ui/components.py       presentational helpers (stat tiles, verdict, meter, key strip, table, log)
ui/charts.py           chart builders — each takes a frame, returns a chart
ui/placeholder.py      static stand-in data
views/                 one module per page, each exposing render(subject)
```

## The four pages

| Page | What it shows |
|---|---|
| **Login simulation** | Passphrase entry, manual timing overrides, the match-score meter, attempt-vs-template comparison, session log. The verdict banner carries the `SECURITY ALERT: BEHAVIORAL PROFILE MISMATCH DETECTED.` state. |
| **Enrolment** | Sample capture controls, the hold-time profile with its two-sigma band, and the captured-sample table. |
| **Model lab** | Classifier and threshold controls, genuine-vs-impostor score separation, error-rate stats, threshold sweep, confusion matrix. |
| **Dataset** | Source and cleaning controls, coverage per subject, and a preview of the raw timing columns. |

## The passphrase

`PASSWORD = ".tie5Roanl"` in `ui/placeholder.py` — the CMU benchmark's fixed
password, which every subject in that dataset types. It is prefilled into the
passphrase inputs on the login and enrolment pages purely so the fields aren't
empty. Nothing stores it and nothing checks it.

## Light and dark

The sidebar **Appearance** toggle switches modes. It defaults to the viewer's
own system appearance (read from `st.context.theme`) and then overrides it.

Two things make this work end to end:

- **Tokens, not hex.** `assets/styles.css` is written against CSS custom
  properties; `assets/light.css` redefines that token block. Almost the whole UI
  flips from those variables alone.
- **Streamlit's own widget internals are repainted from the same tokens.** The
  server-side theme cannot be changed from Python at runtime, so if a widget
  were left to Streamlit it would stay on whichever base theme is running.
  Selectboxes, comboboxes, popovers, checkboxes, buttons, tabs and containers
  are all pinned to tokens instead. All four combinations (either base theme ×
  either toggle setting) were checked in a browser.

For the same reason the data tables are `ui.components.table` rather than
`st.dataframe` — Streamlit renders dataframes to a canvas themed by the server,
which the in-app toggle cannot reach.

The **Preview state** switch on the login page is a separate front-end
affordance, not logic — it swaps the verdict banner between idle, granted, and
denied so both outcomes can be reviewed without a model behind them. Delete it
once scoring is real.

## Wiring it up later

The seams are deliberate:

- `views/*.render(subject)` is the only entry point per page — widget values are
  already keyed (`ov_dwell`, `ml_threshold`, `ds_z`, …), so they can be read from
  `st.session_state` without touching layout.
- `ui/charts.py` functions take a dataframe and return a chart. Swap the frame
  passed in; the chart specs stay.
- `ui/placeholder.py` is the single import to replace with real loading and
  scoring.

## Design notes

- Colours: categorical slots 1 and 2 per mode (`#3987e5`/`#d95926` dark,
  `#2a78d6`/`#eb6834` light) with a reserved status palette. Each pair was
  validated against its own surface for colour-vision-deficiency separation and
  3:1 contrast.
- Charts hold to one y-axis, 2px lines, 10% area washes, hairline gridlines, a
  legend whenever two series share a plot, and sparing direct labels.
- Status is never carried by colour alone — the breached keys in the hold-time
  strip take a marker and a caption as well as the red bar.
