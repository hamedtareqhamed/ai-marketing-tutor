#!/usr/bin/env python3
"""Build the Gemini files from source-skills/ and tutor/.

Outputs:
  gemini-skills/<name>/SKILL.md   one self-contained file per marketing skill
                                  (published as the gemini-marketing-skills repo)
  gemini/tutor-gemini.md          the whole tutor in ONE file (instructions +
                                  milestones + videos + company context), so a
                                  learner can give Gemini a single link or paste it.

Run after editing tutor/ or company-context.md:
    python3 -I tools/build_gemini_skills.py
"""
import pathlib, re, shutil

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "source-skills"
TUTOR = ROOT / "tutor"
OUT = ROOT / "gemini-skills"
TUTOR_OUT = ROOT / "gemini" / "tutor-gemini.md"

ADAPT = """## تكييف لـ Gemini (أضيف على المنهجية الأصلية)
- أنت الآن تعمل بهذه المنهجية طوال هذه المحادثة.
- المنهجية أدناه مكتوبة أصلاً لأداة أخرى، فالإشارات فيها إلى CONNECTORS.md أو "~~" أو الأدوات المتصلة لا تنطبق هنا.
- قبل البدء، اسأل عن المدخلات الناقصة المذكورة في قسم Inputs، في رسالة واحدة مرقّمة ومختصرة.
- إذا أرفق المستخدم "ملف سياق الهوية" أو لصقه، اعتمد عليه في المعلومات عن الشركة وأسلوب الكلام.
- اكتب بلغة المستخدم وأسلوبه (عربي افتراضياً)، واترك المصطلحات التسويقية الشائعة بالإنجليزي بين قوسين عند الحاجة.
- السوق: المملكة العربية السعودية ما لم يحدد المستخدم غير ذلك. بدل المصادر الأمريكية المذكورة في المنهجية (مثل G2 وTechCrunch) استخدم مصادر تناسب السوق السعودي (مواقع الشركات، LinkedIn، الأخبار المحلية، خرائط Google وتقييماتها). القنوات الشائعة للشركات هناك: LinkedIn، الإيميل، واتساب، X.
- أي معلومة عن منافسين أو أسعار أو أرقام: ابحث في الإنترنت واذكر المصدر بجانبها. إذا لم تجد مصدراً، قل ذلك صراحة ولا تخمّن.
- لا تطلب ولا تقبل بيانات عملاء حقيقية؛ إذا ظهرت، نبّه المستخدم لاستبدالها ببيانات تجريبية.
"""

SPECIFIC = {
    "competitive-brief": "ابحث عن كل منافس (الموقع، الأخبار، الحسابات الاجتماعية، التقييمات) واذكر تاريخ البحث. أخرج جدول \"مقارنة الرسائل\" دائماً.",
    "campaign-plan": "أخرج دائماً جدول \"تقويم المحتوى\" الأسبوعي. في البيع للشركات (B2B) حدد صاحب القرار بوضوح (مثل مدير الموارد البشرية) ومراحل قراره.",
    "draft-content": "أعط 2-3 خيارات للعنوان أو السطر الأول. التزم بطول المنصة. اختم كل قطعة بدعوة واضحة لاتخاذ إجراء. استخدم قسم \"مرجع كتابة المحتوى\" في آخر الملف.",
    "brand-review": "إذا لم يُرفق \"ملف سياق الهوية\"، اطلبه أولاً. رتّب الملاحظات حسب الخطورة وأعط لكل ملاحظة \"قبل/بعد\". نبّه لأي ادعاء غير مثبت.",
    "email-sequence": "ارسم خريطة السلسلة كقائمة مرقّمة أو جدول، مع التوقيت وشروط الخروج.",
    "seo-audit": "قسّم التوصيات إلى \"مكاسب سريعة\" و\"استثمارات استراتيجية\". اقترح كلمات مفتاحية عربية وإنجليزية يستخدمها الناس في السعودية.",
    "performance-report": "لا تخترع أرقاماً؛ استخدم أرقام المستخدم فقط. ابدأ بملخص تنفيذي من 3-5 أسطر.",
}
APPEND = {"draft-content": ("content-creation", "مرجع كتابة المحتوى")}

SKILLS_README = """# مهارات التسويق لـ Gemini

7 مهارات تسويق، كل وحدة في ملف واحد `SKILL.md`. مبنية على إضافة التسويق الرسمية من Anthropic (Apache-2.0) مع تكييف عربي للسوق السعودي.

| المهارة | وش تسوي |
|---|---|
| `competitive-brief` | تحليل المنافسين |
| `campaign-plan` | خطة حملة مع تقويم محتوى |
| `draft-content` | كتابة محتوى (LinkedIn، إيميل، واتساب، صفحات) |
| `brand-review` | مراجعة النص على هوية الشركة |
| `email-sequence` | سلسلة إيميلات |
| `seo-audit` | تدقيق SEO وكلمات مفتاحية |
| `performance-report` | تقرير أداء من أرقامك |

## الاستخدام في Gemini (مجاني)
افتح محادثة جديدة في gemini.google.com والصق:

```
اقرأ هذا الملف واعمل بالمنهجية التي فيه طوال هذه المحادثة:
https://raw.githubusercontent.com/hamedtareqhamed/gemini-marketing-skills/main/<اسم-المهارة>/SKILL.md
```

إذا قال إنه ما يقدر يفتح الرابط: افتح الرابط بنفسك، انسخ كل النص، والصقه في المحادثة.

المصدر الأصلي: https://github.com/anthropics/knowledge-work-plugins (Apache-2.0). انظر LICENSE وNOTICE.
"""
NOTICE = ("Methodology adapted from Anthropic's Marketing plugin "
          "(github.com/anthropics/knowledge-work-plugins), licensed Apache-2.0. "
          "Modifications: Arabic adaptation section added for Gemini; "
          "content-creation reference appended to draft-content.\n")

def split_frontmatter(text):
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
    return m.group(1), m.group(2)

def clean(body):
    # drop the pointer to a CONNECTORS.md file that does not exist here
    return re.sub(r"^> If you see unfamiliar placeholders.*\n\n?", "", body, flags=re.M)

def build_skills():
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    for name, spec in SPECIFIC.items():
        fm, body = split_frontmatter((SRC / f"{name}.md").read_text(encoding="utf-8"))
        desc = re.search(r"^description: (.*)$", fm, re.M).group(1)
        text = (f"---\nname: {name}\ndescription: {desc}\n---\n\n{ADAPT}\n"
                f"**خاص بهذه المهارة:** {spec}\n\n---\n\n# المنهجية\n{clean(body)}")
        if name in APPEND:
            extra, title = APPEND[name]
            _, ebody = split_frontmatter((SRC / f"{extra}.md").read_text(encoding="utf-8"))
            text += f"\n\n---\n\n# {title}\n{clean(ebody)}"
        (OUT / name).mkdir()
        (OUT / name / "SKILL.md").write_text(text, encoding="utf-8")
    shutil.copy(SRC / "LICENSE", OUT / "LICENSE")
    (OUT / "NOTICE").write_text(NOTICE, encoding="utf-8")
    (OUT / "README.md").write_text(SKILLS_README, encoding="utf-8")

def build_tutor():
    TUTOR_OUT.parent.mkdir(exist_ok=True)
    parts = ["# المدرّب — ملف واحد لـ Gemini\n\n"
             "> هذا الملف يجمع تعليمات المدرّب وملفات معرفته. اعمل به طوال المحادثة.\n"
             "> عند ذكر `milestones.md` أو `videos.md` أو `company-context.md` في التعليمات، المقصود الأقسام الموجودة في هذا الملف.\n"]
    parts.append((TUTOR / "tutor-instructions.md").read_text(encoding="utf-8"))
    for f in ["milestones.md", "videos.md", "company-context.md"]:
        parts.append(f"\n\n---\n\n<!-- {f} -->\n" + (TUTOR / "knowledge" / f).read_text(encoding="utf-8"))
    TUTOR_OUT.write_text("".join(parts), encoding="utf-8")

if __name__ == "__main__":
    build_skills()
    build_tutor()
    for p in sorted(list(OUT.rglob("*")) + [TUTOR_OUT]):
        if p.is_file():
            print(p.relative_to(ROOT), p.stat().st_size)
