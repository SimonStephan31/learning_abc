"""
Generates the spoken audio clips for "Mein ABC" with a natural Microsoft neural voice (edge-tts).

Usage (from the project folder):
  py tools/make_voice.py --samples                 # voice-samples/*.mp3 + voice-samples/index.html to compare voices
  py tools/make_voice.py                           # (re)generate all clips for all app voices into audio/<voice>/
  py tools/make_voice.py --names "Mia, Ben"        # also make clips for the kids' names
  py tools/make_voice.py --only tanja              # just one voice

Needs: py -m pip install --user edge-tts
"""
import argparse, asyncio, json, os, re, sys
import edge_tts

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Same letters/words as in index.html
LETTERS = [
    ('A', 'Affe'), ('B', 'Banane'), ('C', 'Clown'), ('D', 'Dino'), ('E', 'Elefant'), ('F', 'Fisch'),
    ('G', 'Giraffe'), ('H', 'Hund'), ('I', 'Igel'), ('J', 'Jacke'), ('K', 'Katze'), ('L', 'Löwe'),
    ('M', 'Maus'), ('N', 'Nase'), ('O', 'Oktopus'), ('P', 'Pinguin'), ('Q', 'Qualle'), ('R', 'Rakete'),
    ('S', 'Sonne'), ('T', 'Tiger'), ('U', 'Uhu'), ('V', 'Vogel'), ('W', 'Wal'), ('X', 'Xylofon'),
    ('Y', 'Yo-Yo'), ('Z', 'Zebra'), ('Ä', 'Äpfel'), ('Ö', 'Ölfass'), ('Ü', 'Überraschung'),
]
# How each letter is spoken. Writing the bare letter lets the voice misread it as an
# abbreviation (U → "und", S → "Süd", M → "Meter"), so we spell out the letter's name.
SPOKEN = {
    'A': 'Ah', 'B': 'Beh', 'C': 'Zeh', 'D': 'Deh', 'E': 'Eh', 'F': 'Eff', 'G': 'Geh', 'H': 'Hah',
    'I': 'Ih', 'J': 'Jott', 'K': 'Kah', 'L': 'Ell', 'M': 'Emm', 'N': 'Enn', 'O': 'Oh', 'P': 'Peh',
    'Q': 'Kuh', 'R': 'Err', 'S': 'Ess', 'T': 'Teh', 'U': 'Uh', 'V': 'Fau', 'W': 'Weh', 'X': 'Ix',
    'Y': 'Ypsilon', 'Z': 'Zett', 'Ä': 'Äh', 'Ö': 'Öh', 'Ü': 'Üh',
}
PRAISE = ['Super!', 'Toll gemacht!', 'Prima!', 'Juhu!', 'Klasse!', 'Spitze!', 'Sehr gut!', 'Wow!']
MISC = {
    'hurra': 'Hurra! Fünf Sterne!',
    'go_explore': 'Buchstaben entdecken!',
    'go_find': 'Finde den Buchstaben!',
    'go_trace': 'Buchstaben malen!',
    'go_balloons': 'Luftballons!',
    'go_names': 'Unsere Namen!',
    'title': 'Mein ABC!',
    'test': 'Hallo! Ah wie Affe.',
    # numbers world
    'title_num': 'Meine Zahlen!',
    'go_n_explore': 'Zahlen entdecken!',
    'go_n_count': 'Zähl mit mir!',
    'go_n_find': 'Finde die Zahl!',
    'go_n_trace': 'Zahlen malen!',
    'go_n_balloons': 'Zahlen-Ballons!',
    'think': 'Denk nochmal genau nach!',
    'count_more':'Wie viele sind es? Tipp sie alle an!',
}
NUM_MAX = 100
COUNT_MAX = 20   # the counting game goes up to 20

_UNITS = ['null', 'eins', 'zwei', 'drei', 'vier', 'fünf', 'sechs', 'sieben', 'acht', 'neun', 'zehn',
          'elf', 'zwölf', 'dreizehn', 'vierzehn', 'fünfzehn', 'sechzehn', 'siebzehn', 'achtzehn', 'neunzehn']
_TENS = {2: 'zwanzig', 3: 'dreißig', 4: 'vierzig', 5: 'fünfzig', 6: 'sechzig', 7: 'siebzig', 8: 'achtzig', 9: 'neunzig'}


def german_number(n):
    if n < 20:
        return _UNITS[n]
    if n == 100:
        return 'hundert'
    t, u = divmod(n, 10)
    if u == 0:
        return _TENS[t]
    return ('ein' if u == 1 else _UNITS[u]) + 'und' + _TENS[t]
# The voices the app offers (folder name must match VOICES in index.html)
APP_VOICES = {
    'tanja': ('de-DE-TanjaNeural', 'Tanja'),
    'christoph': ('de-DE-ChristophNeural', 'Christoph'),
    'ingrid': ('de-AT-IngridNeural', 'Ingrid'),
    'jonas': ('de-AT-JonasNeural', 'Jonas'),
    'leni': ('de-CH-LeniNeural', 'Leni'),
}
SAMPLE_TEXT ='Hallo! B wie Banane. Wo ist das M? Super! Das ist das S wie Sonne. Mal das Ü!'
SAMPLE_VOICES = [
    'de-DE-TanjaNeural', 'de-DE-ChristophNeural', 'de-AT-IngridNeural', 'de-AT-JonasNeural',
    'de-CH-LeniNeural', 'en-US-EmmaMultilingualNeural', 'en-US-AvaMultilingualNeural',
]


def key(letter):
    return {'Ä': 'AE', 'Ö': 'OE', 'Ü': 'UE'}.get(letter, letter)


def name_key(name):
    s = name.lower()
    for a, b in (('ä', 'ae'), ('ö', 'oe'), ('ü', 'ue'), ('ß', 'ss')):
        s = s.replace(a, b)
    return 'name_' + re.sub(r'[^a-z0-9]', '', s)


def all_clips(names):
    clips = {}
    for l, w in LETTERS:
        k, s = key(l), SPOKEN[l]
        clips[f'l_{k}'] = f'{s}.'
        clips[f'w_{k}'] = f'{w}.'
        clips[f'intro_{k}'] = f'{s} wie {w}.'
        clips[f'where_{k}'] = f'Wo ist das {s}?'
        clips[f'right_{k}'] = f'Das ist das {s} wie {w}.'
        clips[f'nope_{k}'] = f'Nein, das war das {s}.'
        clips[f'trace_{k}'] = f'Mal das {s}!'
    for n in range(NUM_MAX + 1):
        w = german_number(n).capitalize()
        clips[f'n_{n}'] = f'{w}.'
        clips[f'where_n_{n}'] = f'Wo ist die {w}?'
        clips[f'nope_n_{n}'] = f'Nein, das war die {w}.'
    for n in range(1, COUNT_MAX + 1):
        clips[f'are_n_{n}'] = 'Das ist eins!' if n == 1 else f'Das sind {german_number(n)}!'
    for i, p in enumerate(PRAISE):
        clips[f'p_{i}'] = p
    clips.update(MISC)
    for n in names:
        clips[name_key(n)] = f'{n}!'
    return clips


async def synth(text, voice, path, rate, sem):
    async with sem:
        for attempt in range(4):
            try:
                await edge_tts.Communicate(text, voice, rate=rate, pitch='+4Hz').save(path)
                return
            except Exception as e:  # network hiccups → retry
                if attempt == 3:
                    print(f'FAILED {path}: {e}', file=sys.stderr)
                await asyncio.sleep(1.5)


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--samples', action='store_true')
    ap.add_argument('--only', default='', help='comma-separated voice folder names, default: all')
    ap.add_argument('--rate', default='-8%')
    ap.add_argument('--names', default='')
    ap.add_argument('--force', action='store_true', help='re-create clips that already exist')
    a = ap.parse_args()
    sem = asyncio.Semaphore(6)

    if a.samples:
        out = os.path.join(ROOT, 'voice-samples'); os.makedirs(out, exist_ok=True)
        await asyncio.gather(*(synth(SAMPLE_TEXT, v, os.path.join(out, f'{v}.mp3'), a.rate, sem) for v in SAMPLE_VOICES))
        rows = '\n'.join(f'<h3>{i+1}. {v}</h3><audio controls src="{v}.mp3"></audio>' for i, v in enumerate(SAMPLE_VOICES))
        with open(os.path.join(out, 'index.html'), 'w', encoding='utf-8') as f:
            f.write(f'<!doctype html><meta charset="utf-8"><title>Stimmproben</title>'
                    f'<body style="font-family:sans-serif;padding:2em"><h1>Stimmproben</h1><p>„{SAMPLE_TEXT}“</p>{rows}</body>')
        print('Samples written to', out)
        return

    names = [n.strip() for n in a.names.split(',') if n.strip()]
    only = [v.strip() for v in a.only.split(',') if v.strip()] or list(APP_VOICES)
    audio_dir = os.path.join(ROOT, 'audio')
    jobs = []
    for vid in only:
        voice, display = APP_VOICES[vid]
        out = os.path.join(audio_dir, vid); os.makedirs(out, exist_ok=True)
        clips = all_clips(names)
        clips['hello'] = f'Hallo, ich bin {display}!'
        jobs += [synth(t, voice, os.path.join(out, f'{k}.mp3'), a.rate, sem) for k, t in clips.items()
                 if a.force or not os.path.exists(os.path.join(out, f'{k}.mp3'))]
    await asyncio.gather(*jobs)
    # index of clips that exist for every voice (keeps name clips from earlier runs)
    sets = [set(f[:-4] for f in os.listdir(os.path.join(audio_dir, v)) if f.endswith('.mp3'))
            for v in APP_VOICES if os.path.isdir(os.path.join(audio_dir, v))]
    common = sorted(set.intersection(*sets)) if sets else []
    with open(os.path.join(audio_dir, 'index.json'), 'w', encoding='utf-8') as f:
        json.dump({'voices': list(APP_VOICES), 'clips': common}, f, ensure_ascii=False, indent=0)
    print(f'{len(jobs)} clips generated for {", ".join(only)}; {len(common)} clips in index')


asyncio.run(main())
