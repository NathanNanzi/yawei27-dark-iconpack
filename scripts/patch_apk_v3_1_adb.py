import os, re, shutil, xml.etree.ElementTree as ET

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORKDIR = os.environ.get("YAWEI_ICON_WORKDIR", os.path.join(REPO_ROOT, "work"))
UNPACKED = os.path.join(WORKDIR, "unpacked")

# 1. Load all 450 real launcher ComponentInfos exported from OPPO Find X8s via ADB
raw = open(os.path.join(WORKDIR, "phone_launchers.txt"), encoding="utf-8").read()
phone_comps = []
for line in raw.splitlines():
    s = line.strip()
    if "/" in s and not s.startswith(("priority=", "Activity")):
        pkg, act = s.split("/", 1)
        if act.startswith("."):
            act = pkg + act
        phone_comps.append((pkg, act, f"{pkg}/{act}"))
phone_comps = list(dict.fromkeys(phone_comps))

# 2. Load current appfilter.xml to auto-detect ALL same-package Activity mismatches
af_path = os.path.join(UNPACKED, "assets", "appfilter.xml")
af_text = open(af_path, encoding="utf-8").read()
af_exact = {}
af_by_pkg = {}
for m in re.finditer(r'component="ComponentInfo\{([^}]+)\}"\s+drawable="([^"]+)"', af_text):
    comp, drw = m.group(1), m.group(2)
    af_exact[comp] = drw
    af_by_pkg.setdefault(comp.split("/")[0], []).append(drw)

auto_fixes = []
for pkg, act, full in phone_comps:
    if full not in af_exact and pkg in af_by_pkg:
        # Prefer our custom yawei_dark_* drawable if multiple exist for same package
        drws = af_by_pkg[pkg]
        chosen = next((d for d in drws if d.startswith("yawei_dark_")), drws[0])
        auto_fixes.append((full, chosen))

# 3. Exact package+activity mappings verified directly from phone ADB dump (previously wrong package name)
EXACT_ADB_OVERRIDES = [
    # Accounts (Rosan Accounts)
    ("com.rosan.accounts/com.rosan.accounts.ui.activity.MainActivity", "yawei_dark_accounts"),
    # 小丑牌 BalAtro
    ("org.bal6tro.android/org.love2d.android.GameActivity", "yawei_dark_balatro"),
    # BDV 排球记分
    ("com.bdv.volleyboard.tablet/com.bdv.volleyboard.tablet.MainActivity", "yawei_dark_bdv_volleyball"),
    # Bili Play
    ("io.github.sodarx.biliplay/io.github.sodarx.biliplay.MainActivity", "yawei_dark_bili_play"),
    # Carrier IMS
    ("io.github.vvb2060.ims.mod/io.github.vvb2060.ims.ui.MainActivity", "yawei_dark_carrier_ims"),
    # cosav
    ("com.vip.cos/com.cos.cosav.MainActivity", "yawei_dark_cosav"),
    # 扣子 (Coze / ByteDance Larus)
    ("com.larus.doubaom/com.larus.home.impl.alias.AliasActivity1", "yawei_dark_coze"),
    # 大象银行 (原天星银行 Airstar Bank -> 2026 更名大象银行 EleBank)
    ("com.airstarbank.mobilebanking/cn.futu.trader.launch.activity.LaunchActivity", "yawei_dark_daxiang_bank"),
    # Dock 壁纸
    ("com.along.dockwalls/com.along.dockwalls.activity.MainActivity", "yawei_dark_dock_wallpaper"),
    # DSHAN
    ("app.dsh.android/app.dsh.android.MainActivity", "yawei_dark_dshan"),
    # 净值估算助手 (BetaSmart 养基/净值估算)
    ("com.betasmart.yangji/io.dcloud.PandoraEntry", "yawei_dark_fund_estimator"),
    # 吉利行车助手 (行车记录仪)
    ("com.ligo.avf112014a/com.ligo.znhldvr.SplashActivity", "yawei_dark_geely_drive"),
    # 标准计分器 (TornadoV)
    ("com.tornadov.scoreboard/com.tornadov.scoreboard.ui.SplashActivity", "yawei_dark_std_scoreboard"),
    # 新加坡盈立证券 uSMART SG
    ("com.usmart.sg.stock/com.usmart.stock.enter.LauncherActivity", "yawei_dark_usmart_sg"),
    ("com.usmart.stock/com.usmart.stock.enter.LauncherActivity", "yawei_dark_usmart_sg"),
    # JMComic3
    ("com.example.app/com.example.app.MainActivity", "yawei_dark_jmcomic3"),
    # 图标包本体 (IOS26-标准版 / IOS 高清 / iOS27·尝鲜)
    ("cn.ommiao.iconpack.ios26/cn.ommiao.iconpacktemplate.SplashActivity", "yawei_dark_ios26_std"),
    ("cn.ommiao.iconpacktemplatfcqb/cn.ommiao.iconpacktemplate.SplashActivity", "yawei_dark_ios_hd"),
    ("com.ios.iconpack/cn.ommiao.iconpacktemplate.SplashActivity", "yawei_dark_ios_hd"),
    ("LAZY.APK/cn.ommiao.iconpacktemplate.SplashActivity", "yawei_dark_ios27_preview"),
    ("com.happyrich.os/cn.ommiao.iconpacktemplate.SplashActivity", "yawei_dark_ios27_preview"),
    ("com.shuonan.yawei27dark/cn.ommiao.iconpacktemplate.SplashActivity", "yawei_dark_ios27_preview"),
    # 贝壳找房/租房 (确保主入口也覆盖，保留原贝壳找房图标的同时补全其他可能入口)
    ("com.realsee.dimensionplus/com.realsee.dimensionplus.activity.SplashActivity", "yawei_dark_beike_rent"),
]

# Deduplicate combined list
combined = []
seen = set()
for comp, drw in auto_fixes + EXACT_ADB_OVERRIDES:
    if comp not in seen and comp not in af_exact:
        seen.add(comp)
        combined.append((comp, drw))

print(f"Auto-fixed Activity mismatches: {len(auto_fixes)}")
print(f"Exact ADB package overrides: {len(EXACT_ADB_OVERRIDES)}")
print(f"Total new exact ComponentInfo entries to inject: {len(combined)}")

MARKER = "<!-- === 雅薇暗色 v3.1 ADB实机全量精确对齐 === -->"


def inject(path, entries):
    content = open(path, encoding="utf-8").read()
    if MARKER in content:
        start = content.index(MARKER)
        end = content.rfind("</resources>")
        content = content[:start].rstrip() + "\n" + content[end:]
    idx = content.rfind("</resources>")
    assert idx != -1
    lines = [f'    <item component="ComponentInfo{{{c}}}" drawable="{d}" />' for c, d in entries]
    block = f"\n    {MARKER}\n" + "\n".join(lines) + "\n"
    new_content = content[:idx] + block + content[idx:]
    ET.fromstring(new_content.encode("utf-8"))
    open(path, "w", encoding="utf-8").write(new_content)
    print(f"Patched & validated: {path}")


for rel in ("assets/appfilter.xml", "res/xml/appfilter.xml"):
    p = os.path.join(UNPACKED, rel)
    if os.path.exists(p):
        inject(p, combined)

shutil.copy2(os.path.join(UNPACKED, "assets", "appfilter.xml"), os.path.join(REPO_ROOT, "config", "appfilter.xml"))

# Bump version to 3.1.0 (versionCode 20261217)
yml_path = os.path.join(UNPACKED, "apktool.yml")
yml = open(yml_path, encoding="utf-8").read()
yml = yml.replace("versionCode: 20261216", "versionCode: 20261217").replace("versionName: 3.0.0", "versionName: 3.1.0")
open(yml_path, "w", encoding="utf-8").write(yml)
print("Bumped apktool.yml to versionName 3.1.0 (versionCode 20261217)")
