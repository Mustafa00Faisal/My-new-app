# MOAQIB UI/UX REBUILD 08 — Analytics Command Center

## الهدف
إعادة بناء مركز التحليلات من الصفر بصريًا وتجريبيًا، مع إبقاء بيانات V6 والحسابات ومصادر الرسوم نفسها.

## ما تم بناؤه
- Analytics Command Hero بالهوية الزيتونية/البرتقالية.
- مؤشر دائري لنسبة الإنجاز.
- Collection Health لنسبة تحصيل الأتعاب مع المدفوع والمتبقي.
- Workload Pulse للجارية / المتلكئة / المنجزة.
- Executive Snapshot: إجمالي الأتعاب، متوسط مدة الإنجاز، متوسط الأتعاب، وأتعاب المنجز.
- Chart Cards جديدة لأداء الدوائر وتوزيع الحالات.
- Cashflow Trend لآخر ستة أشهر.
- Top Portfolio Ranking جديد للشركات الأعلى قيمة.

## عقود الصيانة التي يجب عدم كسرها
- Canvas IDs تبقى: `deptPerformanceChart`, `statusDistributionChart`, `paymentsTrendChart`.
- الحساب المالي يبقى عبر `getPaidAmount()` و`getRemainingAmount()`.
- تعريف المنجز يبقى `status === 'completed'`.
- متوسط مدة الإنجاز يستمر بالاعتماد على `createdAt` و`lastUpdate` للمعاملات المنجزة ذات التواريخ الصالحة.
- ترتيب الشركات يبقى حسب مجموع أتعاب معاملاتها، ولا يعدّل `db.transactions`.

## التنظيف
تم حذف presentation القديمة للتحليلات بدل تغطيتها: `v6-insights-*`, `v6-insight-*`, `v6-ranking-*`.

## ملاحظات الأداء
- لم تضف مكتبات جديدة.
- Chart.js ما زالت Lazy كما في طبقة Productivity.
- لا يوجد إعادة حساب أو Mutation إضافي على قاعدة البيانات؛ المؤشرات الجديدة Derived UI فقط.

## ملاحظة الاختبارات
اختبار Records/Quick القديم كان يستخدم تعليق Analytics القديم كحد HTML، فتم تحديث Marker الاختبار إلى تعليق REBUILD 08 الجديد بعد أن ثبت أن التطبيق نفسه سليم.
