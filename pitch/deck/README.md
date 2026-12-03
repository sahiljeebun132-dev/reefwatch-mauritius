# ReefWatch pitch deck (5 slides)

The deck is drawn as one HTML page (`deck.html`, 1920x1080 per slide) in the same field-notebook style as the app:
paper, ink, Fraunces and IBM Plex, Caveat for margin notes, and hand-drawn boxes and arrows from rough.js.
Each slide is rendered to an image and placed full-bleed in `../ReefWatch_Pitch.pptx`, with the talk track in the
speaker notes (`notes.json`). `../ReefWatch_Pitch.pdf` is the same deck as a PDF.

| # | Slide | Talk track, about 45 s each |
|---|-------|-----------------------------|
| 1 | Our reef is changing. Nobody is writing it down. | the problem: 2025 heat stress (real NOAA data), Wakashio, daily damage |
| 2 | Every fisher, skipper and swimmer becomes a reef sensor | the app: Check, Report, Warn, Act |
| 3 | One Autonomous Database runs the whole job | how we used Oracle: APEX, ORDS, ADB, PL/SQL, DBMS_SCHEDULER, OCI Vision, OCI Generative AI (Select AI), IAM |
| 4 | One report of bleached coral, step by step | Oracle in action, from the phone to the WhatsApp bulletin |
| 5 | Cheap to run, live now, ready for one lagoon | cost, roadmap, the ask, QR code to the live app |

The same five beats work as the structure of the pitch video.

## Rebuild

Needs Node with Playwright + Chromium, and Python with `python-pptx` and `Pillow` (`pip install python-pptx Pillow`).
`render.js` clears `out/` first and stops on any error, so a failed render never mixes old and new slides.

```bash
cd pitch/deck
node render.js 2                      # needs Playwright + Chromium; writes out/slide1..5.png at 3840x2160
python3 -c "from PIL import Image; [Image.open(f'out/slide{i}.png').convert('RGB').save(f'out/slide{i}.jpg', quality=90, subsampling=0) for i in range(1,6)]"
python3 build_pptx.py ../ReefWatch_Pitch.pptx   # writes the .pptx and the matching .pdf
```

Fonts load from Google Fonts; for offline rendering put a `fonts_local.css` with local `@font-face` rules next to
`deck.html`. Screenshots in `img/` are from the live app on OCI.
