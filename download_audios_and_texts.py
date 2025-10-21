#!/usr/bin/env python3
# download_audios_and_texts.py
# Downloads surahs text (quran-uthmani) from Al-Quran Cloud and audio recitations for Maher & Abdul Basit.
# Produces surahs.json and audio/maher/surah-001.mp3 ... audio/abdulbasit/surah-114.mp3
#
import os, sys, json, time
try:
    import requests
except ImportError:
    print('Please install requests: pip install requests')
    sys.exit(1)

API_BASE = 'https://api.alquran.cloud/v1'
AUDIO_BASES = {
    'maher': 'https://download.quranicaudio.com/quran/maher_al_muaiqly/',
    'abdulbasit_candidates': [
        'https://download.quranicaudio.com/quran/abdul_basit_abdulsamad/',
        'https://download.quranicaudio.com/quran/abdul_basit_abdulsamad_alhussary/', 
        'https://download.quranicaudio.com/quran/abdul_basit_abdel_samad/'
    ]
}
OUT_FOLDER = '.'
AUDIO_FOLDER_MAHER = os.path.join(OUT_FOLDER, 'audio', 'maher')
AUDIO_FOLDER_AB = os.path.join(OUT_FOLDER, 'audio', 'abdulbasit')
os.makedirs(AUDIO_FOLDER_MAHER, exist_ok=True)
os.makedirs(AUDIO_FOLDER_AB, exist_ok=True)

surahs = {}
for i in range(1,115):
    code = str(i)
    print(f'Fetching surah {i} text...')
    try:
        r = requests.get(f'{API_BASE}/surah/{i}/quran-uthmani', timeout=20)
        r.raise_for_status()
        data = r.json()
        surahs[i] = {
            'number': data['data']['number'],
            'name': data['data']['name'],
            'englishName': data['data']['englishName'],
            'ayahs': [{'numberInSurah': a['numberInSurah'], 'text': a['text']} for a in data['data']['ayahs']]
        }
        time.sleep(0.2)
    except Exception as e:
        print('Failed to fetch text for surah', i, e)
        surahs[i] = {'number': i, 'name': f'سورة {i}', 'englishName':'', 'ayahs':[]}

with open('surahs.json', 'w', encoding='utf-8') as f:
    json.dump(surahs, f, ensure_ascii=False, indent=2)
print('Saved surahs.json')

# download Maher recitations
for i in range(1,115):
    code = str(i).zfill(3)
    url = AUDIO_BASES['maher'] + f'{code}.mp3'
    outpath = os.path.join(AUDIO_FOLDER_MAHER, f'surah-{code}.mp3')
    if os.path.exists(outpath):
        print(outpath, 'already exists, skipping')
        continue
    try:
        print('Downloading Maher', url)
        with requests.get(url, stream=True, timeout=60) as r:
            r.raise_for_status()
            with open(outpath, 'wb') as f:
                for chunk in r.iter_content(chunk_size=8192):
                    f.write(chunk)
        print('Saved', outpath)
    except Exception as e:
        print('Failed to download Maher', url, e)

# download Abdul Basit — try candidate paths
for i in range(1,115):
    code = str(i).zfill(3)
    outpath = os.path.join(AUDIO_FOLDER_AB, f'surah-{code}.mp3')
    if os.path.exists(outpath):
        print(outpath, 'already exists, skipping')
        continue
    success = False
    for base in AUDIO_BASES['abdulbasit_candidates']:
        url = base + f'{code}.mp3'
        try:
            print('Trying Abdul Basit URL', url)
            with requests.get(url, stream=True, timeout=40) as r:
                if r.status_code == 200:
                    with open(outpath, 'wb') as f:
                        for chunk in r.iter_content(chunk_size=8192):
                            f.write(chunk)
                    print('Saved Abdul Basit from', base)
                    success = True
                    break
        except Exception as e:
            print('Error trying', base, e)
    if not success:
        print('Could not find Abdul Basit recitation for surah', code)

print('Finished. Copy the entire folder to your phone and open index.html in browser.'))
