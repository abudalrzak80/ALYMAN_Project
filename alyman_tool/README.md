# ALYMAN Service Tool

أداة صيانة احترافية للهواتف الأندرويد بواجهة حديثة مستوحاة من DFT Pro،
تعمل مباشرة على الكمبيوتر وتعتمد على أدوات **ADB** و **Fastboot** الرسمية.

A professional Android servicing desktop tool with a modern DFT-style tabbed
interface. Built on the official **adb / fastboot** binaries — every operation
is a real subprocess call, nothing is simulated.

---

## ✅ ما الذي تقوم به الأداة فعليًا (Real, working features)

| المجموعة | الوظائف |
|---|---|
| **Info & Diagnostics** | Read Info [ADB] (كل بيانات الجهاز + IMEI للقراءة)، Read Fastboot Vars، Logcat Dump، Screenshot، Run Shell، كشف منفذ EDL 9008 |
| **Reboot Options** | System / Recovery / Bootloader / Fastbootd / Sideload / EDL |
| **Flashing (Fastboot)** | Flash Partition (img)، Boot Image مؤقت، Erase Partition، Set Active Slot، ADB Sideload (zip)، Install APK |
| **Bootloader & Reset** | Unlock/Lock Bootloader (OEM رسمي)، Factory Reset رسمي، معلومات FRP/الحساب |
| **Diagnostic Dial Codes** | أكواد النداء الهندسية لكل شركة (Xiaomi، Huawei، Vivo، OnePlus، Infinix…) |
| **Ports** | كشف منافذ COM و تمييز EDL(9008)/DIAG عبر pyserial |

الأداة تكتشف الأجهزة تلقائيًا وتعرض السيريال والحالة (device / unauthorized /
recovery / sideload) وتنفّذ كل الأوامر في خيط منفصل حتى لا تتجمد الواجهة.

## ⛔ ما لا تقدّمه الأداة (وبشكل مقصود)

- **تغيير / تزوير الـ IMEI** — مخالف للقانون (والأداة الأصلية نفسها تضع نفس التحذير). القراءة فقط متاحة.
- **ثغرات تجاوز FRP / حساب Mi / Account bind** — تُستخدم لفتح الأجهزة المسروقة.
  البديل الشرعي: Factory Reset الرسمي + بيانات المالك، أو خدمة استرجاع الحساب الرسمية من الشركة.

استخدم الأداة فقط على أجهزة تملكها أو مصرّح لك بصيانتها.

---

## 🚀 التشغيل (Setup)

**المتطلبات:** Python 3.10+ ثم:

```bash
pip install -r requirements.txt
```

**تشغيل:**
- Windows: شغّل `run.bat` (يثبّت المتطلبات ويفتح الأداة)
- Linux/macOS: `./run.sh`
- أو يدويًا: `python main.py`

**أدوات الأندرويد:** ضع `adb` و `fastboot` (وملفات DLL على ويندوز) داخل مجلد
`platform-tools/` بجانب الأداة، أو أضفها إلى PATH. حمّلها من:
https://developer.android.com/tools/releases/platform-tools

---

## 🗂 البنية (Project structure)

```
alyman_tool/
├── main.py               # نقطة التشغيل
├── requirements.txt
├── run.bat / run.sh      # مشغّلات
├── platform-tools/       # ضع adb/fastboot هنا
├── core/                 # المنطق الحقيقي (backend)
│   ├── runner.py         # تنفيذ الأوامر وإيجاد adb/fastboot
│   ├── adb.py            # عمليات ADB
│   ├── fastboot.py       # عمليات Fastboot
│   ├── ports.py          # كشف منافذ EDL/DIAG
│   └── data.py           # أكواد النداء والبيانات المرجعية
└── ui/                   # الواجهة (PyQt5)
    ├── main_window.py    # النافذة الرئيسية والتبويبات
    ├── theme.py          # التصميم الحديث (QSS)
    └── worker.py         # تنفيذ في الخلفية
```

## ⚠️ إخلاء مسؤولية
عمليات الفلاش وفتح البوت لودر ومسح الأقسام قد تُتلف الجهاز إن أُسيء استخدامها.
أنت المسؤول عن استخدام الأداة وفق القوانين المحلية.
