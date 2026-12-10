# مدرّب التسويق بالوكلاء الذكيين

مدرّب ذكي (بدل دورة مسجّلة) يعلّم موظفي الشركة — غير التقنيين — كيف:
1. يخلّون Gemini وClaude يبحثون في الإنترنت بمصادر، ويتأكدون منها.
2. يستخدمون إضافة التسويق في Claude (أو مهارات التسويق Skills في Gemini، بنفس أسماء الأوامر) لتسويق خدمة **باصات نقل موظفي الشركات**.

المدرّب **ما ينفّذ الشغل أبداً**: يعطي مهام، ويراجع، ويلمّح، ولا ينتقل المتعلم لمحطة قبل ما يرسل **لقطة شاشة** من نتيجته.

> **تنبيه (ديسمبر 2026):** Google ألغت Gemini Gems واستبدلتها بـ **Skills** (الحسابات الشخصية: الـ Gems للقراءة فقط من 17 نوفمبر، وتُحذف 17 ديسمبر 2026). ومشاركة الـ Skills بين الحسابات **غير متاحة بعد**، فكل موظف يرفع المهارات لحسابه.

## الملفات

| الملف | وش هو | وين يروح |
|---|---|---|
| `tutor/tutor-instructions.md` | عقل المدرّب: القواعد، أسئلة التعارف، التحقق، التلميحات | خانة **Instructions** في Claude Project |
| `tutor/knowledge/milestones.md` | المحطات السبع (M0–M6) ومهامها ودليل كل مهمة | ملف معرفة في الـ Project |
| `tutor/knowledge/videos.md` | 14 فيديو عربي مساعد مربوطة بالمحطات | ملف معرفة في الـ Project |
| `tutor/knowledge/company-context.md` | وصف الشركة وأسواق التدريب | ملف معرفة — **عدّل الحقول بين [أقواس] أولاً** |
| `gemini-skills/` | **8 مجلدات جاهزة للرفع في Gemini**: 7 مهارات تسويق + `marketing-tutor` (المدرّب) | Gemini ← Customize ← Skills |
| `source-skills/` | ملفات إضافة التسويق الأصلية من Anthropic (Apache-2.0) | مصدر لبناء `gemini-skills/` |
| `tools/build_gemini_skills.py` | يعيد بناء `gemini-skills/` بعد أي تعديل على `tutor/` | للمسؤول |

## التشغيل

### 1. التجهيز (المسؤول، مرة واحدة)
1. عدّل `tutor/knowledge/company-context.md`.
2. أعد بناء مجلدات Gemini: `python3 -I tools/build_gemini_skills.py`
3. ضع مجلد `gemini-skills/` في مكان يوصله الموظفين (مثل مجلد Google Drive مشترك).

### 2. المدرّب في Claude (موصى به لكل الموظفين — يشتغل حتى في Claude المجاني، بحد 5 Projects)
Claude ← Projects ← Create project ← الصق محتوى `tutor-instructions.md` في Instructions ← ارفع ملفات `tutor/knowledge/` الثلاثة.
إذا عندكم Claude Team شاركه مع الفريق؛ وإلا كل موظف ينشئه عنده بنفس الملفات.

### 3. المدرّب في Gemini (بديل لمن يفضّل Gemini)
gemini.google.com ← Customize ← Skills ← **Upload files and folders** ← اختر مجلد `gemini-skills/marketing-tutor`.
يبدأه الموظف بكتابة `/marketing-tutor ابدأ` (أو `@` حسب ما يظهر له).

### 4. مهارات التسويق في Gemini (لمسار Gemini — الموظف يسويها بنفسه في المحطة M3)
نفس الطريقة: ارفع كل مجلد من مجلدات `gemini-skills/` السبعة لوحده (`competitive-brief`، `campaign-plan`، `draft-content`، `brand-review`، `email-sequence`، `seo-audit`، `performance-report`).
- الرفع متاح من **متصفح الكمبيوتر أو تطبيق Mac** فقط.
- اسم المجلد لازم يطابق اسم المهارة (جاهز كذا، لا تغيّره).
- المهارات حالياً لا تعمل مع Deep Research وCanvas؛ المدرّب يعرف هذا ويوجّه الموظف.

> لا تضع أي معلومة سرية في التعليمات أو الملفات: من يستلم Project أو مهارة قد يرى محتواها.

## المحطات باختصار

M0 التجهيز ← M1 بحث Gemini وDeep Research ← M2 بحث Claude وClaude in Chrome ← M3 أداة التسويق وسياق الهوية وتحليل المنافسين ← M4 خطة الحملة والمحتوى ← M5 أمر حسب الدور ومراجعة الهوية ← M6 مشروع ختامي وملخص إنجاز للمدير.

كل محطة 15–20 دقيقة تقريباً، ما عدا المشروع الختامي (45–60 دقيقة).
