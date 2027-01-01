# تشغيل AI Reporting HUB لشركة جديدة على جهاز تاني

الملف ده بيتقري من Claude على **الجهاز الجديد** (حساب Claude جديد) بعد ما ينزل حزمة الـ handover من GitHub:
الـ repo الخاص https://github.com/HCPACMA/ai-reporting-hub-plugin ، branch اسمه **handover** (ملف AI-Reporting-HUB-Handover.zip، و VERSION.txt فيه التاريخ). محتاج دخول GitHub بحساب HCPACMA أو حد متضاف على الـ repo.
الحزمة فيها الأدوات بس (plugin + skills + scheduled tasks + الخطوات) — **مفيهاش أي بيانات أو أرقام من الفيحاء**.

## أمر واحد في أول شات
> «اقرأ NEW_COMPANY_SETUP.md ونفّذه: امسح بيانات الشركة القديمة، واعرف الشركة الجديدة فيها كام فرع، وابني نفس الشغل»

## الخطوات (Claude ينفذها بالترتيب)

### 0. حماية — قبل أي مسح
- لو اسم الجهاز (get_device_info.deviceName) هو `faiha-ruh1-057` → **وقف فوراً**. ده جهاز الفيحاء الأصلي، ممنوع المسح عليه.
- اعرض على المستخدم: اسم الجهاز، مسار الفولدر اللي هيتمسح، عدد الملفات وحجمها، واطلب موافقة صريحة مكتوبة («أيوه امسح»). من غير الموافقة دي ماتمسحش حاجة.
- الـ scheduled tasks ماتتعملش لحد ما المسح والبناء يخلصوا.

### 1. مسح بيانات الشركة القديمة (بما فيه فولدر AI Reporting HUB)
- الفولدر القديم على الجهاز الجديد (لو موجود): `...\AI Reporting HUB` — يتمسح بالكامل، بما فيه `_handover` القديم (النسخة الصح هي اللي نزلت من GitHub).
- اطلب صلاحية المسح بـ device_request_delete_permission للفولدر ده بس. لو المستخدم رفض: انقل كل حاجة لـ `_to_delete\` وقوله يمسحه بنفسه.
- **ممنوع**: ملفات خارج الفولدر، و Windows Credential Manager، و ODBC DSNs (دي إعدادات الجهاز مش بيانات).
- اعمل فولدر جديد فاضي `AI Reporting HUB` وضيفه للـ Project (Add folder).

### 2. تركيب الأدوات
- ارفع skills من `plugin/skills-for-claude-ai/` و `account-skills/hany-own/` (و `strategy-pack/` لو محتاج).
- فك `plugin/ai-reporting-hub-plugin_<date>.zip` في الفولدر الجديد تحت `Plugin\` (الـ kits: CFO-Cure-Kit، HR-Cure-Kit، Inventory، finance/inventory agents).
- اربط Cure_MCP على قاعدة الشركة الجديدة (DSN / user / password — من IT الشركة الجديدة، مش من الحزمة).

### 3. اعرف الشركة الجديدة فيها كام فرع
استخدم skill `ai-reporting-by-hanygameel` (قسم «new EXSYS site») و Cure_MCP:
- `cure_organizations` + `cure_branch_status`: الفروع/الكيانات الفعّالة، أسماؤها، وأكواد المنظمات.
- ODBC DSNs على الجهاز: في الفيحاء كل فرع له DSN (EXSYS / FY2 / FY3 / FY4) — اعرف عدد الـ DSNs في الشركة الجديدة واربط كل فرع بالـ DSN بتاعه.
- راجع: حسابات العملاء (12400xx)، حسابات الصندوق/البنك، مراكز التكلفة (طول الكود)، هل NPHIES مفعّل، هل المخزون فيه batches.
- اكتب النتيجة في `BRANCHES.md` في الفولدر الجديد (اسم الفرع، DSN، كود المنظمة، بادئة السندات زي BR1/BR2...) واعرضها على المستخدم للتأكيد.

### 4. ابني نفس الشغل على عدد الفروع ده
- CFO / Modeling Desk: `cfo-cure-hanygameel` — كل الشاشات (القوائم، الضريبة، AR، الموردين، التدفق النقدي، الأصول، الأطباء...) مع قائمة الفروع الجديدة بدل الأربعة.
- HR Command Center: `hr-cure-hanygameel`.
- Inventory Audit: `inventory-audit-dashboard` / `inventory-agents-cure`.
- Finance / Inventory AI departments: `finance-agents-cure`، `inventory-agents-cure`.
- الثيم: `cure-theme` (غيّر الاسم واللوجو للشركة الجديدة).
- كل رقم في الـ skills جاي من الفيحاء = مرجع بس؛ اتأكد منه على بيانات الشركة الجديدة قبل ما تستخدمه.
- انشر الصفحات كـ artifacts جديدة في الحساب الجديد.

### 5. Handover للشركة الجديدة
- اعمل scheduled tasks من `scheduled-tasks/` بعد ما تغيّر فيها: مسار الفولدر، اسم الجهاز، الروابط، وعدد الفروع.
- task الـ handover الليلي بيرفع الحزمة الجديدة (أدوات بس) على GitHub بنفس الطريقة (push_handover_github.sh، branch handover، repo الشركة الجديدة).

## الأسرار
مفيش أي باسورد أو `.env` في الحزمة. بيانات الدخول لـ Cure و GitHub و Gmail بتتعمل من جديد على الجهاز الجديد.
