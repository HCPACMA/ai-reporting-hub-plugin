# AI Reporting HUB — نقل المشروع لحساب Claude تاني

الفولدر ده (`_handover`) بيتحدّث تلقائي كل ليلة. فيه كل حاجة كانت محفوظة في الحساب ومش في الفولدر.

## محتويات _handover
| الفولدر / الملف | فيه إيه |
|---|---|
| `project-docs.zip` | كل وثائق الـ Project (claude/*.md + kit-scripts) |
| `memory/` | الذاكرة: القواعد الثابتة لكل شغلانة (AR، HR، الموردين، النسب، الضريبة...) + account-level.md |
| `plugin/ai-reporting-hub-plugin_<date>.zip` | الـ plugin كامل (8 skills + 19 agent + 2 commands) |
| `plugin/skills-for-claude-ai/` | كل skill في zip لوحده، للرفع على claude.ai |
| `account-skills/hany-own/` | الـ skills الخاصة بالحساب (prompt-optimizer، ar-settlement-map، decision-council-cure، depreciation-toggle ...) |
| `account-skills/strategy-pack/` | حزمة الـ strategy skills (21 skill) |
| `scheduled-tasks/` | نص كل scheduled task عشان تعمله تاني |
| `SETUP_LISTS.md` | الـ connectors، الـ artifacts بلينكاتها ونسخها المحلية، والأسرار |
| `LAST_REFRESH.txt` | آخر مرة الفولدر اتحدّث فيها |
| `NEW_COMPANY_SETUP.md` | تشغيل نفس الشغل لشركة تانية على جهاز تاني: مسح بيانات الفيحاء (بما فيه فولدر AI Reporting HUB، بعد موافقة مكتوبة، وممنوع على جهاز faiha-ruh1-057)، معرفة عدد الفروع، وبناء كل الشاشات |
| `drive/` | حزمة GitHub (أدوات بس، من غير بيانات أو ذاكرة أو وثائق الفيحاء) — بتتبني بـ `build_drive_pack.py` وبتترفع كل ليلة بـ `push_handover_github.sh` على branch `handover` في repo HCPACMA/ai-reporting-hub-plugin |

## الخطوات على الحساب الجديد
1. سجّل دخول في Claude desktop بالحساب الجديد (على نفس الجهاز لو أمكن، عشان Cure_MCP وباقي الـ connectors المحلية تشتغل على طول).
2. اعمل Project جديد باسم **AI Reporting HUB**.
3. من قايمة **+** اختار **Add folder** وضيف: `D:\Financial Management\Financial Report\AI Reporting HUB`
4. **الـ Skills**: Settings > Capabilities > Skills، وارفع كل zip من `plugin/skills-for-claude-ai/` و `account-skills/hany-own/` (و `strategy-pack` لو محتاجها).
5. **وثائق الـ Project**: فك `project-docs.zip` وارفع الملفات في الـ Project (Add content).
6. **الذاكرة**: في أول شات جوه الـ Project اكتب:
   «استورد ملفات الذاكرة من فولدر _handover/memory في ذاكرة الـ Project» — هيستخدم skill الـ import-memory.
7. **التفضيلات**: ضيف في Settings > Profile إن الـ prompt-optimizer يشتغل تلقائي.
8. **الـ Connectors السحابية**: اربط GitHub و Gmail و n8n و Odoo SMC (القايمة في `SETUP_LISTS.md`).
9. **الـ Scheduled tasks**: في شات جوه الـ Project اكتب: «اعمل الـ scheduled tasks اللي في _handover/scheduled-tasks».
10. **الـ Artifacts**: قول «انشر الصفحات المحلية من جديد» — القايمة ونسخها المحلية في `SETUP_LISTS.md`.

## شركة تانية على جهاز تاني
نزّل `AI-Reporting-HUB-Handover.zip` من GitHub (https://github.com/HCPACMA/ai-reporting-hub-plugin/tree/handover)، فكه، وفي أول شات قول: «اقرأ NEW_COMPANY_SETUP.md ونفّذه».

## تحذير
ماتبعتش `HR\HR-Correspondence-App\.env` لأي حد. فيه إعدادات دخول.
