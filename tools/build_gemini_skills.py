#!/usr/bin/env python3
"""Build Gemini Skills folders (gemini-skills/) from source-skills/ and tutor/.

Run again after editing tutor/ or company-context.md:
    python3 -I tools/build_gemini_skills.py
"""
import pathlib, re, shutil

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "source-skills"
TUTOR = ROOT / "tutor"
OUT = ROOT / "gemini-skills"

ADAPT = """## تكييف لـ Gemini (أضيف على المنهجية الأصلية)
- اعمل بالمعلومات التي يعطيها المستخدم في المحادثة والبحث في الإنترنت فقط؛ لا توجد أدوات أو ملفات خارجية متصلة.
- قبل البدء، اسأل عن المدخلات الناقصة المذكورة في قسم Inputs، في رسالة واحدة مرقّمة ومختصرة.
- إذا أرفق المستخدم "ملف سياق الهوية" أو لصقه، اعتمد عليه في المعلومات عن الشركة وأسلوب الكلام.
- اكتب بلغة المستخدم وأسلوبه (عربي افتراضياً)، واترك المصطلحات التسويقية الشائعة بالإنجليزي بين قوسين عند الحاجة.
- السوق: المملكة العربية السعودية ما لم يحدد المستخدم غير ذلك. المنهجية تذكر مصادر أمريكية لشركات البرمجيات (مثل G2 وTechCrunch)؛ استبدلها بمصادر تناسب السوق السعودي (مواقع الشركات، LinkedIn، الأخبار المحلية، خرائط Google وتقييماتها). القنوات الشائعة للشركات هناك: LinkedIn، الإيميل، واتساب، X.
- أي معلومة عن منافسين أو أسعار أو أرقام: ابحث في الإنترنت واذكر المصدر بجانبها. إذا لم تستطع البحث أو لم تجد مصدراً، قل ذلك صراحة ولا تخمّن، واقترح على المستخدم أن يبحث في محادثة Gemini عادية ثم يلصق النتائج هنا.
- لا تطلب ولا تقبل بيانات عملاء حقيقية؛ إذا ظهرت، نبّه المستخدم لاستبدالها ببيانات تجريبية.
"""

SPECIFIC = {
    "competitive-brief": "ابحث عن كل منافس (الموقع، الأخبار، الحسابات الاجتماعية، التقييمات) واذكر تاريخ البحث. أخرج جدول \"مقارنة الرسائل\" دائماً.",
    "campaign-plan": "أخرج دائماً جدول \"تقويم المحتوى\" الأسبوعي. في البيع للشركات (B2B) حدد صاحب القرار بوضوح (مثل مدير الموارد البشرية) ومراحل قراره.",
    "draft-content": "أعط 2-3 خيارات للعنوان أو السطر الأول. التزم بطول المنصة. اختم كل قطعة بدعوة واضحة لاتخاذ إجراء. استخدم ملف content-creation.md المرفق كمرجع للكتابة.",
    "brand-review": "إذا لم يُرفق \"ملف سياق الهوية\"، اطلبه أولاً. رتّب الملاحظات حسب الخطورة وأعط لكل ملاحظة \"قبل/بعد\". نبّه لأي ادعاء غير مثبت.",
    "email-sequence": "ارسم خريطة السلسلة كقائمة مرقّمة أو جدول، مع التوقيت وشروط الخروج.",
    "seo-audit": "قسّم التوصيات إلى \"مكاسب سريعة\" و\"استثمارات استراتيجية\". اقترح كلمات مفتاحية عربية وإنجليزية يستخدمها الناس في السعودية.",
    "performance-report": "لا تخترع أرقاماً؛ استخدم أرقام المستخدم فقط. ابدأ بملخص تنفيذي من 3-5 أسطر.",
}
EXTRA = {"draft-content": ["content-creation.md"]}
ATTRIBUTION = ("\n\n---\nMethodology adapted from Anthropic's Marketing plugin "
               "(github.com/anthropics/knowledge-work-plugins), licensed under Apache-2.0 "
               "(www.apache.org/licenses/LICENSE-2.0). Modified: Arabic adaptation added for Gemini.\n")

def clean(body):
    # drop the line pointing at CONNECTORS.md and the "~~tool" placeholders
    body = re.sub(r"^> If you see unfamiliar placeholders.*\n", "", body, flags=re.M)
    return body.replace("~~", "")

def split_frontmatter(text):
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
    return m.group(1), m.group(2)

def build_marketing():
    for name, spec in SPECIFIC.items():
        fm, body = split_frontmatter((SRC / f"{name}.md").read_text(encoding="utf-8"))
        desc = re.search(r"^description: (.*)$", fm, re.M).group(1)
        d = OUT / name
        d.mkdir(parents=True)
        (d / "SKILL.md").write_text(
            f"---\nname: {name}\ndescription: {desc}\n---\n\n{ADAPT}\n**خاص بهذه المهارة:** {spec}\n\n---\n\n# المنهجية الأصلية\n{clean(body)}{ATTRIBUTION}",
            encoding="utf-8")
        for extra in EXTRA.get(name, []):
            _, ebody = split_frontmatter((SRC / extra).read_text(encoding="utf-8"))
            (d / extra).write_text(clean(ebody), encoding="utf-8")

def build_tutor():
    d = OUT / "marketing-tutor"
    d.mkdir(parents=True)
    body = (TUTOR / "tutor-instructions.md").read_text(encoding="utf-8")
    desc = ("مدرّب التسويق بالوكلاء الذكيين: يعلّم موظفي الشركة خطوة بخطوة استخدام Gemini وClaude "
            "للبحث والتسويق، ويتحقق من تعلّمهم بلقطات الشاشة، ولا ينفّذ العمل عنهم. "
            "Marketing AI-agents tutor for beginner employees.")
    (d / "SKILL.md").write_text(f"---\nname: marketing-tutor\ndescription: {desc}\n---\n\n{body}", encoding="utf-8")
    for f in (TUTOR / "knowledge").glob("*.md"):
        shutil.copy(f, d / f.name)

def build_starter():
    """One file with everything, to attach in any free chat (Gemini/Claude/ChatGPT)."""
    parts = [(TUTOR / "tutor-instructions.md").read_text(encoding="utf-8")]
    for f in ["milestones.md", "company-context.md", "videos.md"]:
        parts.append(f"\n\n---\n\n# الملف: {f}\n\n" + (TUTOR / "knowledge" / f).read_text(encoding="utf-8"))
    (ROOT / "starter").mkdir(exist_ok=True)
    (ROOT / "starter" / "marketing-tutor.md").write_text("".join(parts), encoding="utf-8")

if __name__ == "__main__":
    if OUT.exists():
        shutil.rmtree(OUT)
    build_marketing()
    build_tutor()
    build_starter()
    for p in sorted(OUT.rglob("*")):
        if p.is_file():
            print(p.relative_to(ROOT))
