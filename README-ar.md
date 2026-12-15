# CRASH AI RESEARCH LAB

مختبر بحثي لتسجيل جولات ألعاب Crash وتحليلها إحصائيًا ومقارنة نماذج على بيانات لم ترها أثناء التدريب.

**حدود واضحة:** ليس أداة مراهنة تلقائية، لا يتحكم في حساب MelBet، لا يتجاوز حماية أي موقع، ولا يدّعي أن النتائج السابقة تكشف نتيجة الجولة القادمة. البيانات الاصطناعية موسومة دائمًا بأنها اصطناعية ولا تُخلط بالحقيقية.

## التشغيل
```bash
cd crash-ai-research-lab
python3 -m crash_lab.cli init
python3 -m crash_lab.cli seed-games
python3 -m crash_lab.cli generate-synthetic --rounds 2000
python3 -m crash_lab.cli analyze --game aviator
python3 -m crash_lab.cli compare --game aviator
python3 -m unittest discover -s tests -v
```
قاعدة البيانات الافتراضية: `data/crash_lab.sqlite3` (SQLite، وقابلة للنقل إلى PostgreSQL لاحقًا).

## إدخال بيانات حقيقية يدويًا
انسخ `data/manual_rounds_template.csv` واملأه من مصدر مشروع (إدخال يدوي أو صورة شاشة)، ثم:
```bash
python3 -m crash_lab.cli import-csv path/to/rounds.csv
```
الأوقات بدون منطقة زمنية تُفسَّر بتوقيت Africa/Cairo وتُحفظ أيضًا بـ UTC. التكرار مرفوض، والقيم الناقصة لا تُخمَّن.

## لوحة التحكم
```bash
pip install streamlit
streamlit run dashboard/app.py
```

## الحالة
المرحلة الأولى منفذة ومختبَرة: الإعدادات، قاعدة البيانات، الإدخال اليدوي، البيانات الاصطناعية الموسومة، التحليل الإحصائي، ومقارنة خطوط أساس + Ridge + انحدار لوجستي بتقسيم زمني. Transformer وLSTM وXGBoost وResNet-18 وOCR ووكيل AlphaZero-inspired مراحل لاحقة، واجهاتها موثقة في `docs/ROADMAP-ar.md` ولم تُدَّعَ كمنفذة.
