# خط إنتاج يوم جديد في تطبيق نيهونغو

## الفكرة
كل يوم صفحة جديدة في https://rusteyar-droid.github.io/nihongo/ فيها 8 كلمات، لكل كلمة:
صوت الكلمة + مقطع أنمي + جملة يابانية بترجمة مصرية. ومصدر كل ده مقاطع من موقع clip.cafe
(فيه سطر الحوار الياباني في عنوان الصفحة، والملف mp4 مباشر، وفيه مسار صوت ياباني ja منفصل).

## 1) اختيار الكلمات
كلمات أساسية جديدة، مش مكررة في أي يوم قديم (شوف words في days.json).
لكل كلمة دوّر على مقطع بصوت ياباني:
```
tools web_search --query 'site:clip.cafe <الكلمة> scene anime' --limit 12
```
اختار صفحة:
- عنوانها (سطر الحوار) فيه الكلمة وقصير.
- الأفضل إن الكلمة تبقى في أول الجملة (يبقى مقطع صوت الكلمة هو أول جزء منطوق).
- اتأكد إن الموقع فيه صوت ياباني: `curl https://clip.cafe/hls/<slug>/info.json` ولازم `audio_languages` فيها `ja`.
  (لو فيها en بس، المقطع مدبلج إنجليزي → ارميه واختار غيره.)
- ممنوع: صورة ثابتة أو كارتون أو مقطع مش أنمي. لو مفيش مقطع مناسب لكلمة، شيل الكلمة.

## 2) البناء
اكتب spec.json فيه الكلمات + الصفحة + الجملة + الترجمة، وبعدين:
```
python3 /downloads/nihongo-site/build-day.py /tmp/spec.json
```
السكربت بينزّل الفيديو والصوت الياباني، ويقص صوت الكلمة (1.6 ثانية من البداية، ولو الكلمة في أول الجملة عدّل onset)
وصوت الجملة (7 ثواني)، ويضغط الفيديو 480p، ويعمل ملفات dN_*.js base64، ويحدّث days.json وsw.js (بيفتح نسخة كاش جديدة).

## 3) النشر (GitHub)
1. `tools cloud_browser_scheduler acquire --config config-h --save-cookies --task-description "..." --url "https://github.com/rusteyar-droid/nihongo/new/main?filename=<اسم الملف>"`
2. لكل ملف جديد: صفحة `new/main?filename=NAME` → read-page → خد الـ ref من سطر فيه `textbox "Editing` (خد آخر [ref=nX] في السطر نفسه، لأن الـ value فيه أقواس مربعة) → form-input --value-file → click "Commit changes..." → read-page → click "Commit changes".
3. للملفات المعدّلة (days.json, sw.js): `edit/main/NAME` بنفس الطريقة.
4. استنى Pages: لف على `curl https://rusteyar-droid.github.io/nihongo/sw.js` لحد ما يبان رقم النسخة الجديد (عادة 40-60 ثانية).
5. تحقّق لايف: افتح الموقع بـ `?r=...`، اعمل unregister للـ SW وامسح الكاش، افتح `#/dN`، اتأكد: عدد الكروت، وجود أزرار الفيديو، إن الفيديو بيفتح ومدته > 0، والكويز بيعرض 4 أزرار صوت.
6. اقفل الـ lease: `tools cloud_browser report` لكل موقع + `cloud_browser_scheduler release`.

## ملاحظات
- اليوم الأول (id=1) كلماته وأصواته جاية من مقاطع المستخدم نفسه، ومش بيتلمس.
- الكاش بيزيد رقمه كل يوم؛ الصفحة والـ sw بيحدّثوا نفسهم لما المستخدم يفتح التطبيق.
- لو النهاردة فشل حاجة، متعرضش يوم ناقص: سيب اليوم زي ما هو (ready:false) وقول للمين إيه اللي وقف.
