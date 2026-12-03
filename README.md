# Mein ABC – German alphabet app for toddlers

A web app that installs on the iPad home screen like a regular app: it opens full screen and works offline. You don't need the App Store, a Mac or a developer account.

## Two worlds
The home screen offers **Mein ABC** and **Meine Zahlen**. Inside a world, 🏠 goes back to that world's menu.

**Meine Zahlen:**
| Tile | What it does |
|---|---|
| **123 – Entdecken** | All numbers. Each card shows the numeral and the amount (things up to 20, rows of ten dots above that). Tap the things to count along. |
| **🖐️ Zählen** | A few things appear. Tap each one and the voice counts along: "Eins, zwei, drei … Das sind drei!" |
| **🔍 Finden / ✏️ Malen / 🎈 Ballons** | Same as in the ABC world, but with numbers. |

The level is a parent setting: **Anfänger** (0–10, counting up to 10) or **Fortgeschritten** (0–100, counting up to 20). At the advanced level, Finden offers numbers that look alike (e.g. 47 and 74).

## Mein ABC – modes (picture tiles, so no reading needed)
| Tile | What it does |
|---|---|
| **ABC – Entdecken** | All letters A–Z + Ä Ö Ü. Tap a letter to hear "Beh wie Banane" and see a picture. Swipe or use the arrows to move between letters. |
| **🔍 Finden** | "Wo ist das Emm?" Pick the right letter out of 2–4. A wrong tap gets a gentle wiggle, and after 2 misses the right letter pulses. 5 stars = party. |
| **✏️ Malen** | Trace a big letter with a finger. Once it's mostly coloured in, there's confetti. |
| **🎈 Ballons** | Letter balloons float up. Tap one to pop it and hear the letter. |
| **👧 Namen** | The children's names as letter tiles (shows up once you've entered names). |

**Parent settings:** press and **hold** the ⚙️ in the top-right corner for 1.5 s. There you choose which letters to practise, the children's names, how many choices to show, lowercase on/off and how fast it speaks.

## Putting it on the iPad
For the iPad to install the app and use it offline, it needs to load from an **https** address. Two free options:

**Option A – GitHub Pages (permanent, free)**
1. Create a free account on github.com and a new public repository, e.g. `mein-abc`.
2. Upload all the files from this folder (`index.html`, `manifest.json`, `sw.js`, `icons/`, `audio/`). `tools/` and `.claude/` aren't needed online.
3. Repository → Settings → Pages → Source: "Deploy from a branch", branch `main`, folder `/ (root)`.
4. After about 1 minute it's online at `https://<username>.github.io/mein-abc/`.

**Option B – Netlify Drop**
Go to https://app.netlify.com/drop and drag this folder onto the page. To keep the site, you need a free account.

**Then on the iPad:**
1. Open the address in **Safari**.
2. Share button → **"Zum Home-Bildschirm"**.
3. Start the app once while online. After that it also works offline.

## Voices
On every start the app asks **"Wer spricht mit dir?"** and shows 5 faces: Tanja, Christoph (German), Ingrid, Jonas (Austrian) and Leni (Swiss). You can switch any time with the face in the top-left of the home screen. All speech is pre-made audio in `audio/<voice>/`, generated with Microsoft's natural neural voices (`tools/make_voice.py`). The first time a voice is picked online, the app downloads all of that voice's clips so it also works offline.

The children's names have no audio by default, so the iPad voice says them. To make clips for them, run this on the PC and upload the `audio/` folder again:
```
py tools/make_voice.py --names "Mia, Ben"
```

## Tips
- **Silent switch:** on current iPads the app plays sound even in silent mode. Check the volume if it's quiet.
- **Keep the kids inside the app:** Settings → Bedienungshilfen → **Geführter Zugriff**. Turn it on, then in the app triple-click the top/home button.
- **After changing the app:** raise the version in `sw.js` (`mein-abc-v1` → `v2`) and upload again, so the iPad picks up the new version.
