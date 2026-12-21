"""يبني صفحات الشرح المصوّر في موقع sawalif-tech من قالب صفحة #59.
الاستخدام: python build_articles.py /path/to/sawalif-tech
البيانات في ARTICLES تحت. الصور لازم تكون موجودة في public/sawalif/NN/<key>.webp"""
import json, re, sys, html
ROOT = sys.argv[1] if len(sys.argv) > 1 else '.'
PUB = ROOT + '/public/sawalif'
tpl = open(PUB + '/59/index.html').read()
HEAD_START = tpl[:tpl.index('<title>')]
STYLE = tpl[tpl.index('<link rel="icon"'):tpl.index('</head>')]
STYLE = re.sub(r'<script type="application/ld\+json">.*?</script>\n?', '', STYLE, flags=re.S)
SYMBOLS = tpl[tpl.index('<svg width="0" height="0"'):tpl.index('</body>')]
TT = 'https://www.tiktok.com/@iswtech'

def B(s):  # إنجليزي داخل العربي، والسهم يمشي من اليسار لليمين
    return '<bdi dir="ltr">' + s.replace('←', '→') + '</bdi>'

def rich(s):  # [[...]] = إنجليزي
    return re.sub(r'\[\[(.+?)\]\]', lambda m: B(html.escape(m.group(1))), s)

def plain(s):
    return re.sub(r'\[\[(.+?)\]\]', r'\1', s)

def build(a):
    n = a['n']; base = f'https://sawalif-tech.com/sawalif/{n}/'
    lis = ''.join(f'<li><p><span>{rich(t)}</span></p><img src="{k}.webp" alt="{html.escape(alt)}" loading="{"eager" if i < 2 else "lazy"}"></li>\n' for i, (k, t, alt) in enumerate(a['steps']))
    sections = ''
    for sec in a.get('extra', []):
        sections += f'\n  <h2>{sec["h"]}</h2>\n'
        for p in sec.get('p', []):
            sections += f'  <p style="font-size:18px;margin:0 0 12px">{rich(p)}</p>\n'
        if sec.get('ol'):
            sections += '  <ol class="st">\n' + ''.join(f'<li><p><span>{rich(t)}</span></p><img src="{k}.webp" alt="{html.escape(alt)}" loading="lazy"></li>\n' for k, t, alt in sec['ol']) + '  </ol>\n'
        for bx in sec.get('box', []):
            sections += '  <div class="box">' + ''.join(f'<p>{rich(x)}</p>' for x in bx) + '</div>\n'
    faq = '\n  <h2>أسئلة يسألها الناس</h2>\n' + ''.join(f'  <details class="qa"><summary>{q}</summary><p>{rich(ans)}</p></details>\n' for q, ans in a['faq'])
    faq += f'  <p class="src">المصدر: <a href="{a["src"]}" target="_blank" rel="noopener">توثيق مايكروسوفت</a></p>\n'
    vid = f'{TT}/video/{a["video"]}' if a.get('video') else TT
    vidtxt = 'شوف السالفة على تيك توك' if a.get('video') else 'شوف سوالفنا على تيك توك'
    more = ''.join(f'    <a href="/sawalif/{"%d/" % m if m in a.get("art", []) else "#s%d" % m}"><span class="num">#{m:02d}</span><span>{html.escape(t)}</span></a>\n' for m, t in a['more'])
    ld = [
        {"@context": "https://schema.org", "@type": "HowTo", "name": a['kw'], "description": a['desc'], "inLanguage": "ar",
         "step": [{"@type": "HowToStep", "position": i + 1, "text": plain(t), "image": base + k + '.webp'} for i, (k, t, _) in enumerate(a['steps'])]},
        {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": plain(x)}} for q, x in a['faq']]},
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "مكتبة السوالف", "item": "https://sawalif-tech.com/sawalif/"},
            {"@type": "ListItem", "position": 2, "name": a['kw'], "item": base}]},
    ]
    return (HEAD_START + f'''<title>{a["title"]} · سواليف تقنية</title>
<meta name="description" content="{html.escape(a["desc"])}">
<meta name="keywords" content="{html.escape(a["keywords"])}">
<meta property="og:title" content="{html.escape(a["h1"])} · سالفة #{n}">
<meta property="og:description" content="{html.escape(a["kw"])} خطوة بخطوة بالصور.">
<meta property="og:url" content="{base}">
<meta property="og:image" content="{base}{a["steps"][-1][0]}.webp">
<link rel="canonical" href="{base}">
<meta name="theme-color" content="#0F1113">
''' + STYLE + '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + '''</script>
</head>
<body>
<header class="top"><div class="wrap">
  <a class="brand" href="/" aria-label="سواليف تقنية، الصفحة الرئيسية"><svg width="34" height="34" viewBox="0 0 120 120" aria-hidden="true"><use href="#mark"/></svg><span>سواليف <b>تقنية</b></span></a>
  <nav><a href="/sawalif/">كل السوالف</a></nav>
</div></header>

<main class="art">
''' + f'''  <div class="crumb"><a href="/sawalif/">مكتبة السوالف</a> ← {a["app"]}</div>
  <div class="meta"><span class="tag t-{a.get('tag','how')}">{ {'how':'شروحات','tip':'معلومة سريعة'}[a.get('tag','how')]}</span><span>سالفة <bdi dir="ltr" style="font:inherit">#{n}</bdi> · {a["where"]}</span></div>
  <h1>{a["h1"]}</h1>
  <p class="lead">{rich(a["lead"])}</p>
  <div class="quick"><b>باختصار</b>{B(html.escape(a["quick"]))}</div>

  <h2>{a["h2"]}</h2>
  <ol class="st">
{lis}  </ol>
{sections}{faq}
  <div class="vid"><p>تبي تشوفها فيديو؟ السالفة كاملة في {a["secs"]} ثانية.</p><a class="btn b-tt" href="{vid}" target="_blank" rel="noopener">{vidtxt}</a></div>

  <div class="more"><h2 style="margin-top:0">سوالف ثانية في {a["app"]}</h2>
{more}  </div>
</main>

<footer><div class="wrap"><span>© ٢٠٢٦ سواليف تقنية · <span class="mono">sawalif-tech.com</span></span><span>أسماء البرامج علامات تجارية لأصحابها، والقناة مستقلة وما لها علاقة بمايكروسوفت.</span></div></footer>
''' + SYMBOLS + '</body>\n</html>\n')

ART = [57, 58, 59, 60, 61, 62, 63, 64]
ARTICLES = [
dict(n=57, app='أوتلوك', where='أوتلوك الكلاسيكي · ويندوز', secs='٢٤', video='7719476199319162133',
 title='فحص الإملاء قبل إرسال الإيميل في أوتلوك بالصور | Outlook Spell Check Before Sending',
 kw='تفعيل التدقيق الإملائي قبل الإرسال في أوتلوك',
 desc='كيف تخلي أوتلوك يفحص الأخطاء الإملائية قبل ما يرسل الإيميل: File ← Options ← Mail ← Always check spelling before sending. الشرح بالصور خطوة بخطوة.',
 keywords='التدقيق الإملائي في أوتلوك, فحص الإملاء قبل الإرسال, تصحيح الأخطاء الإملائية في الإيميل, Outlook spell check before sending, Always check spelling before sending',
 h1='توك مرسل إيميل لمديرك… وجاك منه رد: انتبه للأخطاء الإملائية!',
 lead='خل أوتلوك يمسك الغلطة قبل ما يروح الإيميل. هذي طريقة تفعيل التدقيق الإملائي قبل الإرسال في أوتلوك ([[Always check spelling before sending]]). تسويها مرة وحدة بس.',
 quick='File ← Options ← Mail ← Always check spelling before sending ← OK',
 h2='طريقة تفعيل فحص الإملاء قبل الإرسال في أوتلوك',
 steps=[('file','افتح أوتلوك واضغط [[File]].','فحص الإملاء في أوتلوك: زر File'),
        ('opt','من القائمة اختر [[Options]].','قائمة File في أوتلوك وعليها Options'),
        ('mail','من اليسار اختر [[Mail]].','نافذة Outlook Options وقسم Mail'),
        ('chk','تحت [[Compose messages]] حط صح على [[Always check spelling before sending]].','خيار Always check spelling before sending في أوتلوك'),
        ('ok','اضغط [[OK]]. خلاص، تفعّل.','زر OK بعد تفعيل التدقيق الإملائي في أوتلوك')],
 extra=[dict(h='وش يصير لما ترسل؟', ol=[
        ('send','اكتب إيميلك عادي واضغط [[Send]].','زر Send في إيميل فيه غلطة إملائية'),
        ('chg','قبل ما يروح، تطلع نافذة [[Spelling and Grammar]] فيها الكلمة الغلط والتصحيح. اضغط [[Change]].','نافذة Spelling and Grammar في أوتلوك وزر Change'),
        ('done','الكلمة تصححت، والإيميل يكمل إرساله.','الإيميل بعد تصحيح الغلطة الإملائية')]),
        dict(h='قبل ما تبدأ', box=[['الطريقة هذي لأوتلوك الكلاسيكي على ويندوز. أوتلوك الجديد يحط خط تحت الأخطاء وانت تكتب، بس ما يوقف الإرسال.']])],
 faq=[('كيف أخلي أوتلوك يصحح الأخطاء الإملائية قبل الإرسال؟','[[File ← Options ← Mail]]، وتحت [[Compose messages]] حط صح على [[Always check spelling before sending]]، واضغط [[OK]].'),
      ('هل ما يرسل الإيميل إذا فيه غلطة؟','يوقف ويوريك الأخطاء أول، وانت تختار [[Change]] تصححها أو [[Ignore]] تتركها، وبعدها يكمل الإرسال.'),
      ('كيف أقفل الفحص قبل الإرسال؟','نفس المكان: [[File ← Options ← Mail]]، وشيل الصح من [[Always check spelling before sending]].')],
 src='https://support.microsoft.com/office/turn-on-automatic-spell-check-e52376ed-12ea-4930-af60-08d957d53121',
 more=[(60,'اجتماع مع فريق برا: بتوقيتهم ولا توقيتنا؟'),(55,'رجعت من الإجازة ولقيت 300 إيميل؟'),(30,'أرسلت الإيميل… وتذكّرت الغلطة؟')]),

dict(n=58, app='إكسل', where='إكسل · ويندوز', secs='٢٧', video='7719847306178071828',
 title='قائمة منسدلة في إكسل خطوة بخطوة بالصور | Excel Drop-Down List',
 kw='عمل قائمة منسدلة في إكسل',
 desc='طريقة عمل قائمة منسدلة في إكسل (Data Validation): حدد الخانات ← Data ← Data Validation ← List ← اكتب الخيارات ← OK. وإكسل يرفض أي كلمة برا القائمة. بالصور.',
 keywords='قائمة منسدلة في اكسل, عمل قائمة منسدلة, التحقق من صحة البيانات, Data Validation Excel, Excel drop down list, قائمة اختيار في اكسل',
 h1='سويت جدول للفريق… واحد كتب «تم»، والثاني «خلص»، والثالث «تمام»!',
 lead='خلهم يختارون من قائمة بس. هذي طريقة عمل قائمة منسدلة في إكسل ([[Data Validation]])، وأي كلمة برا القائمة إكسل يرفضها.',
 quick='Data ← Data Validation ← Allow: List ← Source ← OK',
 h2='طريقة عمل قائمة منسدلة في إكسل',
 steps=[('sel','حدد الخانات اللي تبي فيها القائمة (مثلاً عمود الحالة).','تحديد الخانات في إكسل قبل عمل القائمة المنسدلة'),
        ('tab','افتح تبويب [[Data]].','تبويب Data في إكسل'),
        ('dv','اضغط [[Data Validation]].','زر Data Validation في إكسل'),
        ('li','تحت [[Allow]] اختر [[List]].','اختيار List في نافذة Data Validation'),
        ('src','في خانة [[Source]] اكتب الخيارات وبينها فاصلة: تم,جاري,متأخر','كتابة خيارات القائمة المنسدلة في خانة Source'),
        ('ok','اضغط [[OK]].','زر OK في نافذة Data Validation')],
 extra=[dict(h='وش يصير بعدها؟', ol=[
        ('item','في كل خانة يطلع سهم صغير، تضغطه وتختار من القائمة.','القائمة المنسدلة في خانة إكسل'),
        ('err','وإذا أحد كتب كلمة برا القائمة، إكسل يرفضها ويطلع له [[Retry]] أو [[Cancel]].','إكسل يرفض قيمة برا القائمة المنسدلة')]),
        dict(h='ملاحظات', box=[['إذا الفاصلة (,) ما زبطت، جرّب الفاصلة المنقوطة (;)، لأنها تختلف حسب إعدادات اللغة في الجهاز.','أو اكتب الخيارات في خانات بالورقة، واختر هالخانات في [[Source]] بدل ما تكتبها.'],['تبي تقفل باقي الجدول عشان محد يخرّبه؟ شوف <a href="/sawalif/#s54" style="color:var(--kh)">سالفة #54</a>.']])],
 faq=[('كيف أسوي قائمة منسدلة في إكسل؟','حدد الخانات ← [[Data ← Data Validation]] ← تحت [[Allow]] اختر [[List]] ← اكتب الخيارات في [[Source]] وبينها فاصلة ← [[OK]].'),
      ('كيف أعدّل خيارات القائمة المنسدلة؟','حدد الخانات وافتح [[Data Validation]] مرة ثانية، وعدّل اللي في [[Source]]، واضغط [[OK]].'),
      ('أقدر آخذ الخيارات من خانات في الورقة؟','إيه، في [[Source]] حدد الخانات اللي فيها الخيارات بدل ما تكتبها.')],
 src='https://support.microsoft.com/office/create-a-drop-down-list-c8472903-0162-4803-9ddb-af034ab956fe',
 more=[(54,'الموظفين يخرّبون جدولك في إكسل؟'),(48,'تكتب رقم الجوال والصفر يطير؟'),(34,'مديرك يبي المتكرر قبل نهاية الدوام؟')]),

dict(n=60, app='أوتلوك', where='أوتلوك الكلاسيكي · ويندوز', secs='٢٧',
 title='إضافة توقيت ثاني في تقويم أوتلوك بالصور | Outlook Second Time Zone',
 kw='إضافة منطقة زمنية ثانية في تقويم أوتلوك',
 desc='كيف تضيف توقيت ثاني في تقويم أوتلوك عشان تعرف وقت الاجتماع بتوقيتك وتوقيتهم: File ← Options ← Calendar ← Show a second time zone. بالصور.',
 keywords='توقيت ثاني في أوتلوك, منطقة زمنية ثانية في التقويم, فرق التوقيت في أوتلوك, Outlook second time zone, Show a second time zone',
 h1='اجتماع مع فريق برا الساعة 10… بتوقيتهم ولا توقيتنا؟',
 lead='لا تحسبها في راسك. هذي طريقة إضافة توقيت ثاني في تقويم أوتلوك ([[Show a second time zone]])، ويطلع لك عمودين ساعات جنب بعض.',
 quick='File ← Options ← Calendar ← Time zones ← Show a second time zone ← OK',
 h2='طريقة إضافة توقيت ثاني في تقويم أوتلوك',
 steps=[('file','افتح أوتلوك واضغط [[File]].','توقيت ثاني في أوتلوك: زر File'),
        ('opt','اختر [[Options]].','قائمة File في أوتلوك وعليها Options'),
        ('cal','من اليسار اختر [[Calendar]].','قسم Calendar في Outlook Options'),
        ('l1','انزل لـ[[Time zones]]، واكتب في [[Label]] اسم لتوقيتك (مثلاً: الرياض).','خانة Label لتوقيت الرياض في أوتلوك'),
        ('chk','حط صح على [[Show a second time zone]].','خيار Show a second time zone في أوتلوك'),
        ('l2','اكتب اسم التوقيت الثاني في [[Label]] (مثلاً: لندن).','خانة Label للتوقيت الثاني في أوتلوك'),
        ('lon','من [[Time zone]] اختر توقيتهم.','اختيار المنطقة الزمنية الثانية في أوتلوك'),
        ('ok','اضغط [[OK]].','زر OK بعد إضافة التوقيت الثاني'),
        ('res','افتح التقويم، ويطلع لك عمود ساعات لكل توقيت.','تقويم أوتلوك فيه توقيتين جنب بعض')],
 extra=[dict(h='ملاحظات', box=[['التوقيت الثاني يطلع في عرض اليوم أو الأسبوع ([[Day]] و[[Week]])، مو في عرض الشهر.','الإعداد يضيف عمود ساعات بس، ومواعيدك ما تتغير.'],['في Microsoft 365 تقدر تضيف توقيت ثالث بعد.','وعلى أوتلوك الجديد: [[Settings ← Calendar ← View]] ← [[Add time zone]].']])],
 faq=[('كيف أضيف توقيت ثاني في تقويم أوتلوك؟','[[File ← Options ← Calendar]]، وتحت [[Time zones]] حط صح على [[Show a second time zone]] واختر التوقيت، و[[OK]].'),
      ('ليش ما يطلع التوقيت الثاني في التقويم؟','يطلع في عرض اليوم أو الأسبوع بس. غيّر العرض من [[Month]] إلى [[Day]] أو [[Week]].'),
      ('هل يغيّر أوقات مواعيدي؟','لا، يضيف عمود ساعات للعرض بس، ومواعيدك تبقى زي ما هي.')],
 src='https://support.microsoft.com/office/add-remove-or-change-time-zones-5ab3e10e-5a6c-46af-ab48-156fedf70c04',
 more=[(57,'مرسل إيميل لمديرك وجاك رد: انتبه للأخطاء الإملائية!'),(43,'ترتب اجتماع مع أكثر من موظف؟'),(25,'إيميل يحتاج نقاش؟ حوّله لاجتماع')]),

dict(n=61, app='باوربوينت', where='باوربوينت · ويندوز', secs='٢٦',
 title='عرض المقدم في باوربوينت: ملاحظاتك قدامك والجمهور ما يشوفها | PowerPoint Presenter View',
 kw='استخدام عرض المقدم Presenter View في باوربوينت',
 desc='كيف تشوف ملاحظاتك في باوربوينت وانت تعرض، والبروجكتر يعرض الشريحة بس: اكتب في Notes ← Slide Show ← Use Presenter View ← From Beginning. بالصور.',
 keywords='عرض المقدم باوربوينت, ملاحظات المتحدث في باوربوينت, إظهار الملاحظات أثناء العرض, PowerPoint Presenter View, speaker notes, Swap Presenter View',
 h1='بتعرض قدام الإدارة… وخايف تنسى وش بتقول؟',
 lead='لا تطبع ورقة. هذي طريقة استخدام عرض المقدم في باوربوينت ([[Presenter View]]): ملاحظاتك على شاشتك، والبروجكتر يعرض الشريحة بس.',
 quick='Notes ← Slide Show ← Use Presenter View ← From Beginning',
 h2='طريقة إظهار الملاحظات وانت تعرض في باوربوينت',
 steps=[('notes','اكتب ملاحظاتك في خانة [[Notes]] تحت كل شريحة.','خانة Notes تحت الشريحة في باوربوينت'),
        ('tab','افتح تبويب [[Slide Show]].','تبويب Slide Show في باوربوينت'),
        ('pv','تأكد إن [[Use Presenter View]] عليه صح.','خيار Use Presenter View في باوربوينت'),
        ('fb','اضغط [[From Beginning]].','زر From Beginning لبدء العرض في باوربوينت'),
        ('view','شاشتك فيها ملاحظاتك والوقت والشريحة الجاية، والبروجكتر يعرض الشريحة بس.','شاشة عرض المقدم Presenter View فيها الملاحظات والوقت')],
 extra=[dict(h='انعكست الشاشتين؟', ol=[
        ('ds','من فوق اضغط [[Display Settings]].','زر Display Settings في Presenter View'),
        ('sw','اختر [[Swap Presenter View and Slide Show]]، وترجع كل شاشة مكانها.','خيار Swap Presenter View and Slide Show في باوربوينت')]),
        dict(h='تبي تتمرن بشاشة وحدة؟', box=[['اضغط [[Alt + F5]]، ويفتح لك عرض المقدم على شاشة جهازك بس.']])],
 faq=[('كيف أشوف ملاحظاتي وانا أعرض في باوربوينت؟','وصّل البروجكتر، وتأكد إن [[Slide Show ← Use Presenter View]] عليه صح، واضغط [[From Beginning]]. الملاحظات تطلع عندك بس.'),
      ('الجمهور يشوف الملاحظات؟','لا، البروجكتر يعرض الشريحة بس، والملاحظات على شاشتك انت.'),
      ('الملاحظات طلعت على البروجكتر، وش أسوي؟','من فوق في عرض المقدم: [[Display Settings ← Swap Presenter View and Slide Show]].')],
 src='https://support.microsoft.com/office/4de90e28-487e-435c-9401-eb49a3801257',
 more=[(23,'بتعرض شاشتك في الاجتماع؟'),(50,'مديرك يبي الملف PDF وانت متوهق؟'),(59,'كتبت تقرير ساعتين وسكرته بدون حفظ؟')]),dict(n=62, app='ويندوز', where='ون درايف · ويندوز', secs='٣٠', video='7721331627674176786',
 title='نسخ سطح المكتب والمستندات احتياطياً في ون درايف بالصور | OneDrive Backup Desktop and Documents',
 kw='نسخ ملفات سطح المكتب احتياطياً في ون درايف',
 desc='كيف تخلي ون درايف يحفظ نسخة من سطح المكتب والمستندات لحاله، وتفتح ملفاتك من أي جهاز لو خرب اللابتوب: OneDrive ← Settings ← Sync and backup ← Manage backup. بالصور.',
 keywords='نسخ احتياطي ون درايف, حفظ سطح المكتب في ون درايف, نسخ المستندات احتياطيا, OneDrive backup desktop, OneDrive folder backup, Manage backup',
 h1='اللابتوب خرب… وتقرير بكرة على سطح المكتب؟',
 lead='خل ون درايف ينسخ سطح المكتب والمستندات لحاله، وتفتح ملفاتك من أي جهاز ثاني بنفس الحساب. هذي طريقة النسخ الاحتياطي في ون درايف ([[OneDrive Backup]]).',
 quick='OneDrive ← Help & Settings ← Settings ← Sync and backup ← Manage backup ← Save changes',
 h2='طريقة نسخ سطح المكتب والمستندات في ون درايف',
 steps=[('od','اضغط أيقونة ون درايف (السحابة) جنب الساعة. ما لقيتها؟ اضغط السهم الصغير جنبها.','أيقونة OneDrive جنب الساعة في ويندوز'),
        ('g','اضغط الترس ([[Help & Settings]]).','زر Help & Settings في ون درايف'),
        ('st','اختر [[Settings]].','قائمة ون درايف وعليها Settings'),
        ('tab','من اليسار اختر [[Sync and backup]].','تبويب Sync and backup في إعدادات ون درايف'),
        ('mb','اضغط [[Manage backup]].','زر Manage backup في ون درايف'),
        ('d','شغّل [[Desktop]] (المكتوب جنبه [[Not backed up]]).','تشغيل النسخ الاحتياطي لسطح المكتب Desktop في ون درايف'),
        ('c','وشغّل [[Documents]] بعد.','تشغيل النسخ الاحتياطي للمستندات Documents في ون درايف'),
        ('sv','اضغط [[Save changes]]. ومن الحين ملفاتك تنحفظ في السحابة أول بأول.','زر Save changes لحفظ إعدادات النسخ الاحتياطي في ون درايف')],
 extra=[dict(h='قبل ما تبدأ', box=[['جهاز الدوام؟ ممكن قسم التقنية (الـIT) مفعّلها لك أو مقفلها، فتأكد منهم.','المساحة المجانية في ون درايف 5 جيجا، ومع Microsoft 365 توصل 1 تيرا.']])],
 faq=[('كيف أخلي ون درايف يحفظ سطح المكتب تلقائياً؟','أيقونة ون درايف جنب الساعة ← [[Help & Settings ← Settings ← Sync and backup ← Manage backup]] ← شغّل [[Desktop]] ← [[Save changes]].'),
      ('كيف أفتح ملفاتي من جهاز ثاني؟','سجّل دخول بنفس حساب ون درايف في الجهاز الثاني، أو من تطبيق ون درايف في الجوال، أو من موقع onedrive.com.'),
      ('كم المساحة المجانية في ون درايف؟','5 جيجا مجاناً، ومع اشتراك Microsoft 365 توصل 1 تيرا.')],
 src='https://support.microsoft.com/office/back-up-your-documents-pictures-and-desktop-folders-with-onedrive-d61a7930-a6fb-4b95-b28a-6552e77c3057',
 more=[(59,'كتبت تقرير ساعتين وسكرته بدون حفظ؟'),(52,'السماعة ما تشتغل والاجتماع بدأ؟'),(46,'زميلك درعم وانت فاتح ملفاتك الشخصية؟')]),
dict(n=63, tag='tip', app='إكسل', where='إكسل · ويندوز', secs='٢٨', video='7721702824995769608',
 title='٤ اختصارات إكسل: الجمع التلقائي وفاصلة الآلاف والنسبة وتاريخ اليوم بالصور | Excel Shortcuts AutoSum Alt+=',
 kw='اختصارات إكسل للجمع التلقائي وتنسيق الأرقام وتاريخ اليوم',
 desc='أربع اختصارات كيبورد في إكسل: Alt + = للجمع التلقائي، وCtrl + Shift + ! لفاصلة الآلاف، وCtrl + Shift + % للنسبة المئوية، وCtrl + ; لتاريخ اليوم. بالصور خطوة بخطوة.',
 keywords='اختصارات اكسل, الجمع التلقائي في اكسل, فاصلة الآلاف في اكسل, تحويل الرقم لنسبة مئوية في اكسل, إدخال تاريخ اليوم في اكسل, Excel keyboard shortcuts, AutoSum shortcut Alt =, Ctrl Shift !, Ctrl Shift %, Ctrl ;',
 h1='تقرير المبيعات مطلوب الحين… وانت تجمع بالحاسبة؟',
 lead='خل الكيبورد يشتغل عنك. هذي أربع اختصارات إكسل ([[Excel Keyboard Shortcuts]]): الجمع التلقائي بـ[[Alt + =]]، وفاصلة الآلاف، والنسبة المئوية، وتاريخ اليوم.',
 quick='Alt + =  |  Ctrl + Shift + !  |  Ctrl + Shift + %  |  Ctrl + ;',
 h2='١. الجمع التلقائي في إكسل بـ Alt + =',
 steps=[('b8','اضغط على الخانة الفاضية تحت عمود الأرقام.','الجمع التلقائي في إكسل: الخانة الفاضية تحت عمود المبيعات'),
        ('sum','اضغط [[Alt + =]]، وإكسل يكتب لك [[=SUM(B3:B7)]] ويحدد الأرقام لحاله.','اختصار Alt + = في إكسل يكتب معادلة SUM'),
        ('ent','اضغط [[Enter]]، والمجموع يطلع.','نتيجة الجمع التلقائي في إكسل بعد Enter')],
 extra=[dict(h='٢. فاصلة الآلاف بـ Ctrl + Shift + !', ol=[
        ('sel4','حدد خانات الأرقام.','تحديد عمود الأرقام في إكسل'),
        ('bang','اضغط [[Ctrl + Shift + !]]، والأرقام تطلع بفاصلة الآلاف ومعها خانتين عشريتين.','اختصار Ctrl + Shift + ! في إكسل يضيف فاصلة الآلاف')]),
        dict(h='٣. النسبة المئوية بـ Ctrl + Shift + %', ol=[
        ('sel5','حدد خانات الكسور (مثلاً عمود تحقيق الهدف).','تحديد عمود تحقيق الهدف في إكسل'),
        ('pct','اضغط [[Ctrl + Shift + %]]، والكسر يصير نسبة: 0.95 تصير 95%.','اختصار Ctrl + Shift + % في إكسل يحول الرقم لنسبة مئوية')]),
        dict(h='٤. تاريخ اليوم بـ Ctrl + ;', ol=[
        ('c1','اضغط على خانة التاريخ.','اختيار خانة التاريخ في إكسل'),
        ('semi','اضغط [[Ctrl + ;]]، وتاريخ اليوم ينكتب في الخانة.','اختصار Ctrl + ; في إكسل يكتب تاريخ اليوم'),
        ('ent6','اضغط [[Enter]]. التاريخ ثابت، وما يتغير بكرة.','تاريخ اليوم ثابت في خانة إكسل بعد Enter')]),
        dict(h='ملاحظات', box=[['لو الاختصار ما اشتغل، خل الكيبورد إنجليزي.','شكل التاريخ يتبع إعدادات جهازك.','الاختصارات هذي على إكسل ويندوز.']])],
 faq=[('وش اختصار الجمع التلقائي في إكسل؟','[[Alt + =]] في الخانة اللي تحت الأرقام، وبعدها [[Enter]].'),
      ('كيف أحط فاصلة الآلاف للأرقام في إكسل بسرعة؟','حدد الخانات واضغط [[Ctrl + Shift + !]]. يطلع الرقم بفاصلة الآلاف وخانتين عشريتين.'),
      ('كيف أحول الرقم لنسبة مئوية في إكسل؟','حدد الخانات واضغط [[Ctrl + Shift + %]]. الرقم 0.95 يصير 95%.'),
      ('كيف أكتب تاريخ اليوم في إكسل بدون ما يتغير؟','[[Ctrl + ;]] يكتب التاريخ كقيمة ثابتة. أما دالة [[=TODAY()]] فتتغير كل يوم.')],
 src='https://support.microsoft.com/office/keyboard-shortcuts-in-excel-1798d9d5-842a-42b8-9c99-9b7213f0040f',
 more=[(58,'كل واحد في الفريق يكتب الحالة بطريقته؟'),(49,'لين متى تسوي كل شي في إكسل بالماوس؟'),(54,'الموظفين يخرّبون جدولك في إكسل؟')]),
dict(n=64, tag='tip', app='باوربوينت', where='باوربوينت · ويندوز', secs='٢٧', video='7721811367656770823',
 title='اختصارات العرض في باوربوينت: القفز لشريحة ومؤشر الليزر والشاشة السوداء بالصور | PowerPoint Slide Show Shortcuts',
 kw='اختصارات الكيبورد وقت العرض في باوربوينت',
 desc='اختصارات باوربوينت وانت تعرض: اكتب رقم الشريحة ثم Enter تقفز لها، وCtrl + L مؤشر الليزر، وB شاشة سوداء، وW شاشة بيضاء. بالصور خطوة بخطوة.',
 keywords='اختصارات باوربوينت, اختصارات العرض التقديمي, الانتقال لشريحة معينة في باوربوينت, مؤشر الليزر في باوربوينت, شاشة سوداء في باوربوينت, PowerPoint keyboard shortcuts, PowerPoint slide show shortcuts, go to slide number, Ctrl L laser pointer, B black screen',
 h1='قاعد تعرض بالباوربوينت… والمدير فجأة سألك عن المبيعات، وهي بالشريحة 7؟',
 lead='لا تقلّب الشرائح وحدة وحدة. هذي اختصارات الكيبورد وقت العرض في باوربوينت ([[PowerPoint Slide Show Shortcuts]]): تقفز لأي شريحة برقمها، وتأشر بمؤشر الليزر، وتسوّد الشاشة عشان العيون تكون عليك.',
 quick='7 + Enter  |  Ctrl + L  |  B  |  W',
 h2='١. تقفز لأي شريحة: رقمها ثم Enter',
 steps=[('k7','وانت تعرض، اكتب رقم الشريحة اللي تبيها (مثلاً [[7]]). ما يتغير شي على الشاشة للحين.','اختصار الانتقال لشريحة في باوربوينت: كتابة رقم الشريحة 7'),
        ('ent','اضغط [[Enter]]، وتقفز للشريحة 7 على طول.','باوربوينت بعد Enter قفز لشريحة المبيعات رقم 7')],
 extra=[dict(h='٢. مؤشر الليزر بـ Ctrl + L', ol=[
        ('ctrl','اضغط [[Ctrl]] وخله ضاغط.','زر Ctrl لتشغيل مؤشر الليزر في باوربوينت'),
        ('lk','واضغط [[L]]، ويطلع مؤشر الليزر الأحمر مكان الماوس.','مؤشر الليزر الأحمر في باوربوينت بعد Ctrl + L'),
        ('ring','حرّك الماوس وأشّر به على الرقم اللي تتكلم عنه.','مؤشر الليزر يأشر على رقم المبيعات في الشريحة')]),
        dict(h='٣. شاشة سوداء بـ B', ol=[
        ('blk','اضغط [[B]]، والشاشة تصير سوداء والعيون كلها عليك.','شاشة سوداء في باوربوينت بعد ضغط B'),
        ('back','اضغط [[B]] مرة ثانية، ويرجع العرض لنفس الشريحة.','العرض يرجع للشريحة بعد ضغط B مرة ثانية')]),
        dict(h='ملاحظات', box=[['[[W]] (أو الفاصلة) تخلي الشاشة بيضاء، و[[B]] تقدر تبدلها بالنقطة.','[[Ctrl + A]] يرجّع سهم الماوس العادي بعد الليزر.'],['لو الاختصار ما اشتغل، خل الكيبورد إنجليزي.','الاختصارات هذي وقت العرض ([[Slide Show]]) على باوربوينت ويندوز.']])],
 faq=[('كيف أروح لشريحة معينة وانا أعرض في باوربوينت؟','اكتب رقم الشريحة واضغط [[Enter]]، وتقفز لها على طول.'),
      ('وش اختصار مؤشر الليزر في باوربوينت؟','[[Ctrl + L]] وانت تعرض، وترجع السهم العادي بـ[[Ctrl + A]].'),
      ('كيف أخلي الشاشة سوداء وقت العرض؟','اضغط [[B]] (أو النقطة)، واضغطها مرة ثانية يرجع العرض. و[[W]] (أو الفاصلة) تخليها بيضاء.')],
 src='https://support.microsoft.com/office/use-keyboard-shortcuts-to-deliver-powerpoint-presentations-1524ffce-bd2a-45f4-9a7f-f18b992b93a0',
 more=[(61,'بتعرض قدام الإدارة وخايف تنسى وش بتقول؟'),(23,'بتعرض شاشتك في الاجتماع؟'),(63,'تقرير المبيعات مطلوب الحين وانت تجمع بالحاسبة؟')]),
]

if __name__ == '__main__':
    for a in ARTICLES:
        a['art'] = ART
        open(f'{PUB}/{a["n"]}/index.html', 'w').write(build(a))
        print('built', a['n'])
