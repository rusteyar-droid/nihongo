#!/usr/bin/env python3
"""يبني ملفات يوم جديد للتطبيق من مقاطع clip.cafe.
الاستخدام: python3 build-day.py spec.json
spec.json = {"id":3,"title":"اليوم التالت","words":[
  {"key":"...", "jp":"...", "ar":"...", "meaning":"...", "kana":["..."],
   "sjp":"الجملة اليابانية", "sar":"الترجمة", "page":"https://clip.cafe/.../"}]}
بيكتب: dN_*.js في نفس المجلد، ويحدّث days.json وsw.js.
"""
import json, os, re, subprocess, base64, sys

UA = 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120 Safari/537.36'
SITE = os.path.dirname(os.path.abspath(__file__))
TMP = '/tmp/daybuild'
os.makedirs(TMP, exist_ok=True)

def sh(c):
    return subprocess.run(c, shell=True, capture_output=True, text=True)

def build(spec):
    did = spec['id']
    words = spec['words']
    media = []
    for w in words:
        k = w['key']
        page = w['page'].rstrip('/') + '/'
        slug = page.rstrip('/').split('/')[-1]
        html = sh(f'curl -s -A "{UA}" "{page}"').stdout
        m = re.search(r'https://clip\.cafe/videos/[^"\' ]+\.mp4', html)
        if not m:
            raise SystemExit(f'no mp4 for {k}')
        mp4 = f'{TMP}/{k}.mp4'
        ja = f'{TMP}/{k}_ja.m4a'
        sh(f'curl -s -A "{UA}" -o {mp4} "{m.group(0)}"')
        sh(f'ffmpeg -hide_banner -loglevel error -y -i "https://clip.cafe/hls/{slug}/audio-ja.m3u8" -c:a aac -b:a 96k {ja}')
        if not os.path.exists(ja) or os.path.getsize(ja) < 5000:
            raise SystemExit(f'no japanese audio for {k}')
        on = float(w.get('onset', 0.0))
        wd = float(w.get('worddur', 1.6))
        wo = f'{TMP}/w_{k}.ogg'; so = f'{TMP}/s_{k}.ogg'; vo = f'{TMP}/v_{k}.mp4'
        sh(f'ffmpeg -hide_banner -loglevel error -y -ss {max(0,on-0.1)} -t {wd+0.25} -i {ja} '
           f'-af "afade=t=out:st={wd}:d=0.25" -ac 1 -ar 24000 -c:a libopus -b:a 24k {wo}')
        sh(f'ffmpeg -hide_banner -loglevel error -y -t 7 -i {ja} '
           f'-af "afade=t=out:st=6.6:d=0.4" -ac 1 -ar 24000 -c:a libopus -b:a 24k {so}')
        sh(f'ffmpeg -hide_banner -loglevel error -y -t 7 -i {mp4} -an -vf "scale=480:-2,fps=12" '
           f'-c:v libx264 -profile:v baseline -crf 33 -preset veryfast -movflags +faststart {vo}')
        b = lambda p, mt: f'data:{mt};base64,' + base64.b64encode(open(p, 'rb').read()).decode()
        media.append((f'w{did}_{k}', b(wo, 'audio/ogg')))
        media.append((f's{did}_{k}', b(so, 'audio/ogg')))
        media.append((f'v{did}_{k}', b(vo, 'video/mp4')))
    files = []; cur = {}; size = 0
    for key, data in media:
        line = f'window.MEDIA["{key}"] = "{data}";\n'
        if size + len(line) > 190000 and cur:
            files.append(cur); cur = {}; size = 0
        cur[key] = data; size += len(line)
    if cur: files.append(cur)
    names = []
    for i, chunk in enumerate(files, 1):
        name = f'd{did}_{i}.js'
        with open(f'{SITE}/{name}', 'w') as f:
            f.write('window.MEDIA = window.MEDIA || {};\n')
            for kk, vv in chunk.items():
                f.write(f'window.MEDIA["{kk}"] = "{vv}";\n')
        names.append(name)
    jw = []
    for w in words:
        k = w['key']
        jw.append(dict(key=k, jp=w['jp'], ar=w['ar'], meaning=w['meaning'], kana=w['kana'],
                       audio=f'w{did}_{k}',
                       clips=[dict(label='صوت الكلمة', audio=f'w{did}_{k}'),
                              dict(label='فيديو الأنمي', video=f'v{did}_{k}')],
                       sentence=dict(jp=w['sjp'], ar=w['sar'], audio=f's{did}_{k}')))
    days = json.load(open(f'{SITE}/days.json'))
    days['days'] = [d for d in days['days'] if d['id'] != did]
    days['days'].append(dict(id=did, title=spec['title'], ready=True, files=names, words=jw))
    days['days'].sort(key=lambda d: d['id'])
    json.dump(days, open(f'{SITE}/days.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    sw = open(f'{SITE}/sw.js').read()
    ver = int(re.search(r"nihongo-v(\d+)", sw).group(1)) + 1
    sw = re.sub(r"const VERSION = 'nihongo-v\d+';", f"const VERSION = 'nihongo-v{ver}';", sw)
    for n in names:
        if f"'./{n}'" not in sw:
            sw = sw.replace("];", f"  './{n}',\n];", 1) if False else sw
    # append assets before closing bracket of ASSETS
    idx = sw.index('const ASSETS = [')
    end = sw.index('];', idx)
    body = sw[idx:end].rstrip()
    if not body.endswith(','):
        body += ','
    for n in names:
        if f"'./{n}'" not in body:
            body = body + f"\n  './{n}',"
    sw = sw[:idx] + body + "\n" + sw[end:]
    open(f'{SITE}/sw.js', 'w').write(sw)
    print(json.dumps({'files': names, 'version': ver, 'words': len(words)}, ensure_ascii=False))

if __name__ == '__main__':
    build(json.load(open(sys.argv[1])))
