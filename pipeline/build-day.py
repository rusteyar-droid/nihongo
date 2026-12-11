#!/usr/bin/env python3
"""يبني ملفات يوم جديد للتطبيق من مقاطع clip.cafe.
الاستخدام: python3 build-day.py spec.json
spec.json = {"id":3,"title":"اليوم التالت","words":[
  {"key":"...", "jp":"...", "ar":"...", "meaning":"...", "kana":["..."],
   "sjp":"الجملة اليابانية", "sar":"الترجمة", "page":"https://clip.cafe/.../",
   "chars":["https://clip.cafe/.../", "https://clip.cafe/.../"]}]}

chars = مقاطع أنمي إضافية للكلمة (صوت ياباني)، كل واحد يتقص ٣.٢ ثانية ويظهر كزر رقم.
لازم تتأكد قبل ما تحطها إن صوتها فيه الكلمة فعلًا (حوّل المقطع لنص وشوف الكلمة موجودة).

بيكتب: dN_*.js (صوت الكلمة + الجملة) و a-<key>.js (أصوات الشخصيات) و vN_*.js (الفيديو 1080p)،
ويحدّث days.json وsw.js.
"""
import json, os, re, subprocess, base64, sys

UA = 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120 Safari/537.36'
SITE = os.path.dirname(os.path.abspath(__file__))
TMP = '/tmp/daybuild'
os.makedirs(TMP, exist_ok=True)

# جودة الفيديو: 1080p (المصدر 1920x1080)، ١٢ إطار/ثانية، crf 36 ≈ ٣٠٠ كيلو للمقطع ٧ ثواني
VID_SCALE = 1920
VID_FPS = 12
VID_CRF = 36
# حد الملف الواحد: form-input في GitHub بيرفض أكبر من 256 كيلو، فنسيب هامش
CHUNK = 180000
# لو اليوم كله (base64) عدّى الحد ده، السكربت بينزل تلقائيًا لـ720p
DAY_LIMIT = 6 * 1024 * 1024
LOW_SCALE = 1280
LOW_CRF = 33
# طول صوت الشخصية: ٣.٢ ثانية (زي اليوم الأول)
CHAR_SEC = 3.2


def sh(c):
    return subprocess.run(c, shell=True, capture_output=True, text=True)


def ja_audio(page, slug):
    info = sh(f'curl -sS -m 20 -A "{UA}" "https://clip.cafe/hls/{slug}/info.json"').stdout
    try:
        inf = json.loads(info)
    except Exception:
        inf = {}
    if 'ja' not in (inf.get('audio_languages') or []):
        return None
    out = f'{TMP}/{slug[:40]}.m4a'
    sh(f'ffmpeg -hide_banner -loglevel error -y -i "https://clip.cafe/hls/{slug}/audio-ja.m3u8" '
       f'-c:a aac -b:a 96k "{out}"')
    if not os.path.exists(out) or os.path.getsize(out) < 5000:
        return None
    return out


def write_chunks(prefix, items):
    """items = [(key, data_uri)] → ملفات prefix_N.js بحجم أقل من CHUNK، والبيانات الطويلة تتقسم بـ +=."""
    files, cur, size = [], [], 0
    for key, data in items:
        first = True
        while data:
            room = CHUNK - size - 80
            if room < 20000:
                files.append(cur); cur = []; size = 0; room = CHUNK - 80
            part, data = data[:room], data[room:]
            op = '=' if first else '+='
            first = False
            line = f'window.MEDIA["{key}"] {op} "{part}";\n'
            cur.append(line); size += len(line)
    if cur:
        files.append(cur)
    names = []
    for i, lines in enumerate(files, 1):
        name = f'{prefix}.js' if len(files) == 1 else f'{prefix}_{i}.js'
        with open(f'{SITE}/{name}', 'w') as f:
            f.write('window.MEDIA = window.MEDIA || {};\n')
            for ln in lines:
                f.write(ln)
        names.append(name)
    return names


def build(spec):
    did = spec['id']
    words = spec['words']
    media = []
    videos = []
    char_files = []
    for w in words:
        k = w['key']
        page = w['page'].rstrip('/') + '/'
        slug = page.rstrip('/').split('/')[-1]
        html = sh(f'curl -sS -A "{UA}" "{page}"').stdout
        m = re.search(r'https://clip\.cafe/videos/[^"\' ]+\.mp4', html)
        if not m:
            raise SystemExit(f'no mp4 for {k}')
        mp4 = f'{TMP}/{k}.mp4'
        sh(f'curl -sS -A "{UA}" -o {mp4} "{m.group(0)}"')
        ja = ja_audio(page, slug)
        if not ja:
            raise SystemExit(f'no japanese audio for {k}')
        on = float(w.get('onset', 0.0))
        wd = float(w.get('worddur', 1.6))
        wo = f'{TMP}/w_{k}.ogg'; so = f'{TMP}/s_{k}.ogg'; vo = f'{TMP}/v_{k}.mp4'
        sh(f'ffmpeg -hide_banner -loglevel error -y -ss {max(0,on-0.1)} -t {wd+0.25} -i {ja} '
           f'-af "afade=t=out:st={wd}:d=0.25" -ac 1 -ar 24000 -c:a libopus -b:a 24k {wo}')
        sh(f'ffmpeg -hide_banner -loglevel error -y -t 7 -i {ja} '
           f'-af "afade=t=out:st=6.6:d=0.4" -ac 1 -ar 24000 -c:a libopus -b:a 24k {so}')
        sh(f'ffmpeg -hide_banner -loglevel error -y -t 7 -i {mp4} -an '
           f'-vf "scale={VID_SCALE}:-2,fps={VID_FPS}" -c:v libx264 -profile:v baseline '
           f'-crf {VID_CRF} -preset veryfast -movflags +faststart {vo}')
        b = lambda p, mt: f'data:{mt};base64,' + base64.b64encode(open(p, 'rb').read()).decode()
        media.append((f'w{did}_{k}', b(wo, 'audio/ogg')))
        media.append((f's{did}_{k}', b(so, 'audio/ogg')))
        videos.append((f'v{did}_{k}', vo, mp4))

        # أصوات الشخصيات (مقاطع أنمي إضافية للكلمة)
        char_items = []
        for j, cp in enumerate(w.get('chars') or [], 1):
            cp = cp.rstrip('/') + '/'
            cslug = cp.rstrip('/').split('/')[-1]
            cja = ja_audio(cp, cslug)
            if not cja:
                raise SystemExit(f'no japanese audio for char clip {cslug} ({k})')
            co = f'{TMP}/a_{k}_{j}.ogg'
            sh(f'ffmpeg -hide_banner -loglevel error -y -t {CHAR_SEC} -i {cja} '
               f'-ac 1 -ar 24000 -c:a libopus -b:a 24k {co}')
            char_items.append((f'a_{k}_{j}', b(co, 'audio/ogg')))
        if char_items:
            char_files += write_chunks(f'a-{k}', char_items)

    # جودة أعلى لو مش هتعدّي حد حجم اليوم
    total = sum(os.path.getsize(p) for _, p, _ in videos) * 4 // 3
    total += sum(len(d) for _, d in media)
    if total > DAY_LIMIT and videos:
        print(f'day too big ({total // 1024} KB) → re-encoding videos at 720p', file=sys.stderr)
        for key, vo, mp4 in videos:
            sh(f'ffmpeg -hide_banner -loglevel error -y -t 7 -i {mp4} -an '
               f'-vf "scale={LOW_SCALE}:-2,fps={VID_FPS}" -c:v libx264 -profile:v baseline '
               f'-crf {LOW_CRF} -preset veryfast -movflags +faststart {vo}')
    for key, vo, mp4 in videos:
        media.append((key, f'data:video/mp4;base64,' + base64.b64encode(open(vo, 'rb').read()).decode()))

    names = write_chunks(f'd{did}', media)
    labels = '١٢٣٤٥٦٧٨٩'
    jw = []
    for w in words:
        k = w['key']
        clips = [dict(label='صوت الكلمة', audio=f'w{did}_{k}'),
                 dict(label='فيديو الأنمي', video=f'v{did}_{k}')]
        for j in range(1, len(w.get('chars') or []) + 1):
            clips.append(dict(label=labels[j-1], audio=f'a_{k}_{j}', char=True))
        jw.append(dict(key=k, jp=w['jp'], ar=w['ar'], meaning=w['meaning'], kana=w['kana'],
                       audio=f'w{did}_{k}', clips=clips,
                       sentence=dict(jp=w['sjp'], ar=w['sar'], audio=f's{did}_{k}')))
    days = json.load(open(f'{SITE}/days.json'))
    days['days'] = [d for d in days['days'] if d['id'] != did]
    days['days'].append(dict(id=did, title=spec['title'], ready=True,
                             files=names + char_files, words=jw))
    days['days'].sort(key=lambda d: d['id'])
    json.dump(days, open(f'{SITE}/days.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    open(f'{SITE}/days.json', 'a').write('\n')

    sw = open(f'{SITE}/sw.js').read()
    ver = int(re.search(r"nihongo-v(\d+)", sw).group(1)) + 1
    sw = re.sub(r"const VERSION = 'nihongo-v\d+';", f"const VERSION = 'nihongo-v{ver}';", sw)
    idx = sw.index('const ASSETS = [')
    end = sw.index('];', idx)
    body = sw[idx:end].rstrip()
    if not body.endswith(','):
        body += ','          # من غير الفاصلة دي sw.js بيطلع خطأ syntax والـSW مش بيتثبت
    for n in names + char_files:
        if f"'./{n}'" not in body:
            body = body + f"\n  './{n}',"
    sw = sw[:idx] + body + "\n" + sw[end:]
    open(f'{SITE}/sw.js', 'w').write(sw)
    print(json.dumps({'files': names, 'char_files': char_files, 'version': ver,
                      'words': len(words)}, ensure_ascii=False))


if __name__ == '__main__':
    build(json.load(open(sys.argv[1])))
