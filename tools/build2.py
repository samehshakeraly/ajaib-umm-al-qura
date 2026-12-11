"""Build «عجائب أم القرى» with the project reader kit.
usage: python3 build2.py draft.md reader-template.html palette.css out/index.html"""
import re, sys, html, json

src, tplf, palf, out = sys.argv[1:5]
text = open(src, encoding='utf-8').read()
FOL = {'001r': ('1أ', 'f01a'), '001v': ('1ب', 'f01b'), '002r': ('2أ', 'f02a'), '002v': ('2ب', 'f02b'),
       '003r': ('3أ', 'f03a'), '003v': ('3ب', 'f03b'), '004r': ('4أ', 'f04a')}
notes = []
GLOSS = {
 'الوابور': 'الوابور: السفينة البخارية (الباخرة)، والكلمة من الإيطالية vapore أي البخار، وشاعت في مصر والحجاز. ويقصد المؤلف السفن التي حملت الحجاج في البحر إلى السويس ثم إلى جدة.',
 'ومن شربه للجوع أشبعه الله': 'تخريج: في زمزم حديث أبي ذر في صحيح مسلم: «إنها مباركة، إنها طعام طُعم». وحديث جابر «ماء زمزم لما شُرب له» أخرجه ابن ماجه (3062) وأحمد، صحّحه بعض المحدثين وحسّنه آخرون، وفي بعض رواياته ذكر الشبع والريّ والشفاء.',
 'الصلاة فيها بمائة ألف صلاة': 'تخريج: في حديث جابر عند ابن ماجه (1406): «وصلاة في المسجد الحرام أفضل من مائة ألف صلاة فيما سواه»، وإسناده صحيح.',
 'وصدقة درهم فيها بمائة ألف درهم': 'في الرسالة المنسوبة إلى الحسن البصري في فضائل مكة: «ومن تصدق فيها بدرهم كتب الله له مائة ألف درهم صدقة». ونسبة هذه الرسالة إلى الحسن موضع نظر عند الباحثين.',
 'ومعصية فيها بمائة ألف معصية': 'لم نقف على تضعيف المعصية بمائة ألف في حديث مرفوع، وليس في الرسالة المنسوبة إلى الحسن البصري.',
 'كيوم ولدته أمه': 'هذا اللفظ معروف في حديث «من حج لله فلم يرفث ولم يفسق رجع كيوم ولدته أمه» (البخاري ومسلم من حديث أبي هريرة)، وهو في فضل الحج لا في استلام الحجر. وفي استلام الحجر أحاديث أخرى في تكفير الخطايا.',
 'لا يفتقر أبدًا': 'لعله يشير إلى حديث «تابعوا بين الحج والعمرة فإنهما ينفيان الفقر والذنوب» (الترمذي والنسائي).',
 'خمسة عشر موضعًا': 'في الرسالة المنسوبة إلى الحسن البصري في فضائل مكة: «وما على وجه الأرض بلدة يستجاب فيها الدعاء في خمسة عشر موضعًا إلا مكة».',
 'التكرور': 'التكرور: له معنيان. (1) مملكة تاريخية في وادي نهر السنغال، على حدود السنغال وموريتانيا اليوم، وقلبها إقليم فوتا تورو: https://www.google.com/maps/search/?api=1&query=Podor,+Senegal (2) وفي الحجاز صار اسمًا عامًّا لمسلمي غرب أفريقيا كلهم، وهو مراد المؤلف على الأرجح، وبلده غالبًا منطقة تنبكت حيث حُفظت المخطوطة: https://www.google.com/maps/search/?api=1&query=Timbuktu,+Mali',
 'السدنة': 'السدنة: خَدَمة الكعبة وحَفَظة مفتاحها، وهم بنو شيبة.',
 'المرسى': 'المرسى: الميناء.',
 'جبل نور': 'جبل النور: هو جبل حراء، وفيه الغار الذي كان النبي ﷺ يتعبّد فيه.',
 'اليمام': 'يريد حمام الحرم.',
}
glossed = set()

def fn(t):
    notes.append(t)
    n = len(notes)
    return f'<button class="fn" data-note="{html.escape(t)}" aria-label="هامش {n}">{n}</button>'

def render(seg):
    seg = html.escape(seg, quote=False)
    seg = re.sub(r'(\S+) \{؟\}', lambda m: f'<span class="unc">{m.group(1)}</span>' + fn('قراءة غير مستوثقة؛ الرسم في الأصل غير واضح.'), seg)
    seg = re.sub(r'\[(?:في الحاشية|فوق السطر|فوقها): ([^\]]+)\]', lambda m: fn(f'في الأصل فوق السطر أو في الحاشية: «{m.group(1)}».'), seg)
    seg = re.sub(r'\[([^\]:]+): (في الحاشية|فوق السطر)\]', lambda m: fn(f'«{m.group(1)}» مكتوبة في الأصل {m.group(2)}.'), seg)
    seg = re.sub(r'\[في الأصل: ([^\]]+)\]', lambda m: fn(f'في الأصل: «{m.group(1)}»، والمثبت يقتضيه السياق.'), seg)
    seg = re.sub(r'\[حاشية: ([^\]]+)\]', lambda m: fn(m.group(1)), seg)
    seg = re.sub(r'\[كذا\]', lambda m: fn('كذا في الأصل، والمراد سنة 1322هـ (1904م).'), seg)
    seg = re.sub(r'\[تعقيبة: ([^\]]+)\]', lambda m: fn(f'في آخر الصفحة تعقيبة: «{m.group(1)}».'), seg)
    seg = re.sub(r'\[([^\]]+)\]', r'<span class="add">[\1]</span>', seg)
    first = True
    def lac(m):
        nonlocal first
        r = '<span class="lac">…</span>' + (fn('موضع مطموس الحبر لم يُقرأ.') if first else '')
        first = False
        return r
    seg = re.sub('…', lac, seg)
    for word, gloss in GLOSS.items():
        if word not in glossed and word in seg:
            glossed.add(word)
            seg = seg.replace(word, word + fn(gloss), 1)
    seg = re.sub(r'⟦(\d)([أب])⟧', lambda m: f'<span class="f" data-f="{m.group(1)}{m.group(2)}">{m.group(1)}{m.group(2)}</span>', seg)
    return seg

# join pages into one stream with inline folio tokens
pages = re.findall(r'## \[[^\]]+\] \((\d{3}[rv])\)[^\n]*\n(.*?)(?=\n## |\Z)', text, re.S)
stream = ''
for fol, content in pages:
    if fol not in FOL:
        continue
    lines = [l.strip() for l in content.strip().split('\n') if l.strip() and not re.match(r'\[(رقم|آخر|تنبيه)', l)]
    stream += f' ⟦{FOL[fol][0]}⟧ ' + ' '.join(lines)
stream = stream.strip()

# sections: author's preface / wonders / colophon
pre_end = stream.index('ومنها ')
col_start = stream.index('قال المؤلف الحاج')
pre, mid, col = stream[:pre_end], stream[pre_end:col_start], stream[col_start:]
body = ['<div class="sec" id="s1"><span>مقدمة المؤلف</span><em>من المحقق</em></div>']
pre = pre.replace('بسم الله الرحمن الرحيم، صلى الله على سيدنا محمد وسلم. ', 'بسم الله الرحمن الرحيم، صلى الله على سيدنا محمد وسلم.\n')
b1, rest = pre.split('\n', 1)
body.append(f'<p class="basmala">{render(b1)}</p>')
body.append(f'<p>{render(rest.strip())}</p>')
body.append('<div class="sec" id="s2"><span>العجائب</span><em>من المحقق</em></div>')
parts = [p.strip() for p in re.split(r'(?=\[ومنها )|(?<!\[)(?=ومنها )', mid) if p.strip()]
count = 0
for p in parts:
    count += 1
    body.append(f'<p class="w" id="w{count}"><a class="wn" href="#w{count}">{count}</a>{render(p)}</p>')
body.append('<div class="sec" id="s3"><span>خاتمة المؤلف</span><em>من المحقق</em></div>')
body.append(f'<p>{render(col)}</p>')

# renumber footnotes in reading order
joined = '\n'.join(body)
order_ids = [int(m) for m in re.findall(r'aria-label="هامش (\d+)"', joined)]
remap = {o: i for i, o in enumerate(order_ids, 1)}
joined = re.sub(r'aria-label="هامش (\d+)">(\d+)</button>', lambda m: f'aria-label="هامش {remap[int(m.group(1))]}">{remap[int(m.group(1))]}</button>', joined)
notes = [notes[o - 1] for o in order_ids]
body = [joined]
folios = {v[0]: v[1] for k, v in FOL.items()}
def linkify(t):
    return re.sub(r'(https://[^\s]+)', lambda m: f'<a href="{m.group(1)}" target="_blank" rel="noopener">خريطة</a>', html.escape(t))
notes_html = ''.join(f'<li id="n{i}">{linkify(t)}</li>' for i, t in enumerate(notes, 1))
end = '<div class="endnote">تمّت الرسالة بحمد الله. وفي الورقة 4ب أسطر قصيرة بخط آخر ليست من الرسالة.</div>'

tpl = open(tplf, encoding='utf-8').read()
pal = open(palf, encoding='utf-8').read()
pal_root = pal[pal.index(':root{'):]
# replace the three :root blocks (from first ":root{" to the end of the data-theme dark line)
a = tpl.index(':root{')
b = tpl.index(':root[data-theme="dark"]')
b = tpl.index('\n', b) + 1
tpl = tpl[:a] + pal_root.strip() + '\n' + tpl[b:]
extra = '''.unc{border-bottom:2px dotted var(--gold)}
.add{color:var(--gold)}
.lac{color:var(--soft)}
.read p.w{position:relative;padding-inline-start:40px}
.shw{border-color:var(--gold)}
.read p.rev{text-align:center;font-size:14px;color:var(--soft);margin:-8px auto 20px;max-width:520px;line-height:1.9}
.rmap{margin:10px 0 14px}.rmap img{width:100%;border-radius:10px;border:1px solid var(--line);cursor:zoom-in;display:block}.rmap figcaption{font-size:13px;color:var(--soft);margin-top:6px;line-height:1.8}
.shw .lead{font-size:15px;color:var(--soft);margin:0 0 .4em}
.shw h4{font-size:16px;color:var(--gold);margin:14px 0 4px}
.shw li{margin:3px 0}
.shw li.note{list-style:none;color:var(--soft);font-size:13.5px}
.go{display:inline-block;min-width:24px;text-align:center;font:700 12px var(--ui);color:var(--gold);background:var(--chip);border-radius:12px;padding:0 7px;margin-inline-start:4px;text-decoration:none}
.go:hover{background:var(--tint3)}
.wn{position:absolute;inset-inline-start:0;top:.55em;width:28px;height:28px;border-radius:50%;background:var(--chip);color:var(--gold);font:700 13px var(--ui);display:flex;align-items:center;justify-content:center;text-decoration:none;scroll-margin-top:110px}
'''
tpl = tpl.replace('</style>', extra + '</style>', 1)

about_old = tpl[tpl.index('<details class="about">'):tpl.index('</details>') + len('</details>')]
about = f'''<details class="about"><summary>عن المخطوطة وطريقة التحقيق</summary><div class="in">
   <p style="font-size:15px;line-height:1.95;margin:0 0 .6em">رسالة قصيرة كتبها <b>الحاج محمد بن فودي صنب السوداني</b>، حاجّ من بلاد التكرور (غرب أفريقيا)، بعد رجوعه من الحج، عدّ فيها ما رآه أو سمعه من عجائب مكة والحرم والمشاعر، يبدأ كل واحدة منها بقوله «ومنها أن…». وفرغ منها في السادس من ربيع الآخر سنة 1322هـ (1904م). النسخة في مكتبة ماما حيدرة بتنبكت (مالي)، رقم 4478 (SAV BMH 04478)، في 4 أوراق، والنص في 1أ–4أ. ولم نقف على طبعة سابقة لها.</p>
   <ul>
    <li>الإملاء حديث، وعلامات الترقيم وتقسيم الفقرات وترقيم العجائب ({count}) من وضع المحقق.</li>
    <li>رقم الورقة في النص مثل <span class="f" style="cursor:default">2أ</span> يدل على بداية الورقة في الأصل، والضغط عليه يعرض صورتها.</li>
    <li>ما بين [ ] زيادة يقتضيها السياق، وما تحته نقط زرقاء قراءة غير مستوثقة، و«…» موضع مطموس لم يُقرأ. والهوامش ({len(notes)}) نصية، ومعها هوامش لتخريج الأحاديث والآثار ولشرح الغريب.</li>
    <li>العناوين الزرقاء الصغيرة مضافة من المحقق، وليست في الأصل.</li>
    <li>صور الصفحات من نسخة <a href="https://www.vhmml.org/readingRoom/view/696415">vHMML</a>، وحقوقها لـ HMML ومكتبة ماما حيدرة.</li>
   </ul></div></details>'''
import os
shw = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'shawahid.html'), encoding='utf-8').read()
tpl = tpl.replace(about_old, about + '\n' + shw)
tpl = tpl.replace('<div class="wh" dir="ltr">@samehshakeraly</div></div>', '<div class="wh" dir="ltr">@samehshakeraly</div></div>\n  <p class="rev">نشرة أولى قيد المراجعة: في النص 10 قراءات غير مستوثقة مميَّزة بخط منقوط، ونرحّب بتصويب أهل الاختصاص بالخط السوداني.</p>', 1)
tpl = tpl.replace('<title>رسالة لطيفة للمنشليلي</title>', '<title>عجائب أم القرى لمن أراده من الورى</title>\n<meta name="claude:search" content="قارئ إلكتروني لنص عربي محقق من مخطوط: رسالة قصيرة في عجائب مكة كتبها حاج من غرب أفريقيا سنة 1322هـ. النص مقسّم إلى عجائب مرقمة مع هوامش نصية، وصورة صفحة المخطوط بجانبه تتبدل مع القراءة. فيه بحث وفهرس ومظهر ليلي.">')
tpl = tpl.replace('<b>رسالة لطيفة في سيرة نبينا محمد ﷺ</b><small>علي المنشليلي المالكي · نسخة جامعة برنستون، مجموعة جاريت 231H</small>',
                  '<b>عجائب أم القرى لمن أراده من الورى</b><small>الحاج محمد بن فودي صنب السوداني · مكتبة ماما حيدرة بتنبكت، 4478</small>')
tpl = tpl.replace('<span class="tot"> من 59</span>', '<span class="tot"> من 4</span>')
tpl = tpl.replace('placeholder="ابحث في النص… مثال: خديجة"', 'placeholder="ابحث في النص… مثال: زمزم"')
tpl = tpl.replace('<b id="curF">1ب</b>', '<b id="curF">1أ</b>').replace('<b id="msF">1ب</b>', '<b id="msF">1أ</b>')
tpl = tpl.replace('<div class="chk"><input type="checkbox" id="redT" checked><label for="redT">تمييز ما كُتب بالأحمر في الأصل</label></div>\n', '')
tpl = tpl.replace("$('#redT').onchange=e=>$('#read').classList.toggle('hide-red',!e.target.checked);\n", '')
for k, v in {'{{TEXT}}': '\n'.join(body), '{{END}}': end, '{{NOTES}}': notes_html, '{{FOLIOS}}': json.dumps(folios, ensure_ascii=False)}.items():
    assert k in tpl, k
    tpl = tpl.replace(k, v)
open(out, 'w', encoding='utf-8').write(tpl)
print('wonders', count, 'notes', len(notes))
