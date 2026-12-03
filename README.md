# Mein ABC – German alphabet app for toddlers

A web app that installs on the iPad home screen like a regular app: it opens full screen and works offline. You don't need the App Store, a Mac or a developer account.

## Modes (picture tiles, so no reading needed)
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
2. Upload all the files from this folder (`index.html`, `manifest.json`, `sw.js`, `icons/`).
3. Repository → Settings → Pages → Source: "Deploy from a branch", branch `main`, folder `/ (root)`.
4. After about 1 minute it's online at `https://<username>.github.io/mein-abc/`.

**Option B – Netlify Drop**
Go to https://app.netlify.com/drop and drag this folder onto the page. To keep the site, you need a free account.

**Then on the iPad:**
1. Open the address in **Safari**.
2. Share button → **"Zum Home-Bildschirm"**.
3. Start the app once while online. After that it also works offline.

## Tips
- **Sound:** speech uses the iPad's built-in German voice. If it sounds robotic, download a better voice: Settings → Bedienungshilfen → Gesprochene Inhalte → Stimmen → Deutsch (e.g. "Anna (Erweitert)").
- **Silent mode** can mute the sound effects, so turn the volume up.
- **Keep the kids inside the app:** Settings → Bedienungshilfen → **Geführter Zugriff**. Turn it on, then in the app triple-click the top/home button.
- **After changing the app:** raise the version in `sw.js` (`mein-abc-v1` → `v2`) and upload again, so the iPad picks up the new version.
