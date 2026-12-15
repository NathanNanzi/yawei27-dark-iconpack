import os, shutil, xml.etree.ElementTree as ET

WORKDIR = os.environ.get("YAWEI_ICON_WORKDIR", os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "work"))
UNPACKED = os.path.join(WORKDIR, "unpacked")
FINAL_ICONS = os.path.join(WORKDIR, "final_icons")
DRAWABLE_DIR = os.path.join(UNPACKED, "res", "drawable-nodpi")

# 1. Replace 4 existing light/low-res drawables in-place with our 1024x1024 dark glass versions
INPLACE_REPLACE = {
    "shizuku": "icon18e6c83a",
    "alipay_hk": "icon86a1b847",
    "bili_comic": "icon797b77ef",
    "identity_v": "icon9ae03aa9",
}

for src_name, dst_drawable in INPLACE_REPLACE.items():
    src = os.path.join(FINAL_ICONS, f"{src_name}.png")
    dst = os.path.join(DRAWABLE_DIR, f"{dst_drawable}.png")
    assert os.path.exists(src), f"Missing {src}"
    shutil.copy2(src, dst)
    print(f"Replaced existing drawable: {dst_drawable}.png <- {src_name}.png")

# 2. Add 28 new drawables with clean prefix yawei_dark_
NEW_ICONS = [
    ("hail", "雹"),
    ("klook", "客路旅行"),
    ("xiangyu", "相寓"),
    ("boyu", "泊寓"),
    ("beike_rent", "贝壳租房"),
    ("zhuxiaobang", "住小帮"),
    ("home_assistant", "Home Assistant"),
    ("petkit", "小佩宠物"),
    ("idaily", "iDaily"),
    ("kazumi", "Kazumi"),
    ("petsnowy", "糯雪宠物"),
    ("balatro", "小丑牌 BalAtro"),
    ("cloud_genshin", "云·原神"),
    ("muse", "Muse"),
    ("grok_bot", "Grok Bot"),
    ("discord", "Discord"),
    ("sina_finance", "新浪财经"),
    ("xueqiu", "雪球"),
    ("guosen", "国信金太阳"),
    ("ths_futures", "同花顺期货通"),
    ("usmart_sg", "新加坡盈立证券"),
    ("futu", "富途牛牛"),
    ("cls", "财联社"),
    ("geely", "吉利汽车"),
    ("mira", "Mira"),
    ("sesame_fund", "芝麻养基"),
    ("melox", "弥乐"),
    ("binibini", "BiniBini"),
]

for key, label in NEW_ICONS:
    src = os.path.join(FINAL_ICONS, f"{key}.png")
    dst_name = f"yawei_dark_{key}"
    dst = os.path.join(DRAWABLE_DIR, f"{dst_name}.png")
    assert os.path.exists(src), f"Missing {src}"
    shutil.copy2(src, dst)
print(f"Copied {len(NEW_ICONS)} new 1024x1024 drawables to res/drawable-nodpi/")

# 3. Comprehensive ComponentInfo mappings (verified from local source / Arcticons / Lawnicons / 超清版)
APPFILTER_ADDITIONS = [
    # Shizuku (additional activities alongside existing MainActivity)
    ("Shizuku", "moe.shizuku.privileged.api/moe.shizuku.manager.flutter.FlutterHostActivity", "icon18e6c83a"),
    ("Shizuku", "moe.shizuku.privileged.api/af.shizuku.manager.LauncherAlias", "icon18e6c83a"),
    # 雹 (Hail)
    ("雹", "com.aistra.hail/com.aistra.hail.ui.main.MainActivity", "yawei_dark_hail"),
    # 客路旅行 (Klook)
    ("客路旅行", "com.klook/com.klooklib.MainActivity", "yawei_dark_klook"),
    ("客路旅行", "com.klook/com.klook.activity.WelcomeActivity", "yawei_dark_klook"),
    ("客路旅行", "com.klook/com.klook.activity.SplashActivity", "yawei_dark_klook"),
    # 相寓
    ("相寓", "com.wiwj.xiangyucustomer/com.wiwj.xiangyucustomer.ui.splash.SplashActivity", "yawei_dark_xiangyu"),
    ("相寓", "com.wiwj.xiangyucustomer/com.wiwj.xiangyucustomer.MainActivity", "yawei_dark_xiangyu"),
    ("相寓", "com.bacic5i5j.xiangyu/com.bacic5i5j.xiangyu.SplashActivity", "yawei_dark_xiangyu"),
    # 泊寓
    ("泊寓", "com.shenzhen.vanke.vankeyi/com.shenzhen.vanke.vankeyi.ui.activity.SplashActivity", "yawei_dark_boyu"),
    ("泊寓", "com.vanke.boyu/com.vanke.boyu.SplashActivity", "yawei_dark_boyu"),
    ("泊寓", "com.vanke.wy.boyu/com.vanke.wy.boyu.MainActivity", "yawei_dark_boyu"),
    # 贝壳租房 (轻享租房)
    ("贝壳租房", "com.ke.rent/com.ke.rent.SplashActivity", "yawei_dark_beike_rent"),
    ("贝壳租房", "com.ke.rent/com.ke.rent.MainActivity", "yawei_dark_beike_rent"),
    ("贝壳租房", "com.lianjia.rent/com.lianjia.rent.MainActivity", "yawei_dark_beike_rent"),
    ("贝壳租房", "com.ke.home/com.ke.home.SplashActivity", "yawei_dark_beike_rent"),
    # 住小帮
    ("住小帮", "com.ss.android.homed/com.ss.android.homed.main.activity.MainActivity", "yawei_dark_zhuxiaobang"),
    ("住小帮", "com.ss.android.homed/com.ss.android.homed.splash.SplashActivity", "yawei_dark_zhuxiaobang"),
    # Home Assistant
    ("Home Assistant", "io.homeassistant.companion.android/io.homeassistant.companion.android.launch.LaunchActivity", "yawei_dark_home_assistant"),
    ("Home Assistant", "io.homeassistant.companion.android.minimal/io.homeassistant.companion.android.launch.LaunchActivity", "yawei_dark_home_assistant"),
    # 小佩宠物
    ("小佩宠物", "com.petkit.android/com.petkit.android.activities.registe.SplashActivity", "yawei_dark_petkit"),
    ("小佩宠物", "com.petkit.oversea/com.petkit.android.activities.registe.SplashActivity", "yawei_dark_petkit"),
    ("小佩宠物", "com.petkit.android/com.petkit.android.activities.home.HomeActivity", "yawei_dark_petkit"),
    # iDaily
    ("iDaily", "com.clover.idaily/com.clover.idaily.MainActivity", "yawei_dark_idaily"),
    ("iDaily", "com.idaily.android/com.idaily.android.MainActivity", "yawei_dark_idaily"),
    ("iDaily", "com.idaily.news/com.idaily.news.MainActivity", "yawei_dark_idaily"),
    # Kazumi
    ("Kazumi", "com.predidit.kazumi/com.example.kazumi.MainActivity", "yawei_dark_kazumi"),
    ("Kazumi", "com.predidit.kazumi/com.predidit.kazumi.MainActivity", "yawei_dark_kazumi"),
    # 糯雪宠物
    ("糯雪宠物", "com.petsnowy/com.petsnowy.MainActivity", "yawei_dark_petsnowy"),
    ("糯雪宠物", "com.petsnowy.app/com.petsnowy.app.MainActivity", "yawei_dark_petsnowy"),
    # 哔哩哔哩漫画 (already has icon797b77ef for SplashActivity, add MainActivity fallback)
    ("哔哩哔哩漫画", "com.bilibili.comic/com.bilibili.comic.home.view.MainActivity", "icon797b77ef"),
    # 小丑牌 BalAtro (all major official & port variants)
    ("小丑牌 BalAtro", "com.playstack.balatro.android/org.love2d.android.PlatformActivity", "yawei_dark_balatro"),
    ("小丑牌 BalAtro", "com.playstack.balatro.android/com.min.n.MainActivity", "yawei_dark_balatro"),
    ("小丑牌 BalAtro", "com.playstack.balatro.android/com.byfen.archiver.MainActivity", "yawei_dark_balatro"),
    ("小丑牌 BalAtro", "com.unofficial.balatro/org.love2d.android.GameActivity", "yawei_dark_balatro"),
    ("小丑牌 BalAtro", "systems.shorty.lmm.balatro/org.love2d.android.GameActivity", "yawei_dark_balatro"),
    ("小丑牌 BalAtro", "me.wangyw15.balatro/com.releasedata.ReleaseDataActivity.SplashActivityKing", "yawei_dark_balatro"),
    ("小丑牌 BalAtro", "com.dwprod.balatro/org.love2d.android.GameActivity", "yawei_dark_balatro"),
    # 第五人格 (official NetEase + channels; original icon9ae03aa9 replaced in-place)
    ("第五人格", "com.netease.dwrg/com.netease.dwrg.Launcher", "icon9ae03aa9"),
    ("第五人格", "com.netease.dwrg/com.netease.ntunisdk.external.protocol.ProtocolLauncher", "icon9ae03aa9"),
    ("第五人格", "com.netease.dwrg/com.netease.neox.NeoXActivity", "icon9ae03aa9"),
    ("第五人格", "com.netease.dwrg.bili/com.netease.ntunisdk.external.protocol.ProtocolLauncher", "icon9ae03aa9"),
    # 云·原神
    ("云·原神", "com.miHoYo.cloudgames.ys/com.mihoyo.cloudgame.ui.SplashActivity", "yawei_dark_cloud_genshin"),
    ("云·原神", "com.miHoYo.cloudgames.ys/com.mihoyo.cloudgame.ui.MainActivity", "yawei_dark_cloud_genshin"),
    # Muse
    ("Muse", "com.facebook.aura/com.facebook.aura.MainActivity", "yawei_dark_muse"),
    ("Muse", "com.muse.app/com.muse.app.MainActivity", "yawei_dark_muse"),
    # Grok Bot
    ("Grok Bot", "ai.x.grok.bot/ai.x.grok.bot.MainActivity", "yawei_dark_grok_bot"),
    # Discord (all standard & icon-alias activities)
    ("Discord", "com.discord/com.discord.main.MainDefault", "yawei_dark_discord"),
    ("Discord", "com.discord/com.discord.main.MainActivity", "yawei_dark_discord"),
    ("Discord", "com.discord/com.discord.MainActivity", "yawei_dark_discord"),
    ("Discord", "com.discord/com.discord.app.AppActivity$Main", "yawei_dark_discord"),
    # 新浪财经 (verified from 超清版)
    ("新浪财经", "cn.com.sina.finance/cn.com.sina.finance.start.ui.LoadingActivity", "yawei_dark_sina_finance"),
    ("新浪财经", "cn.com.sina.finance/cn.com.sina.finance.MainActivity", "yawei_dark_sina_finance"),
    # 雪球 (verified from 超清版)
    ("雪球", "com.xueqiu.android/com.xueqiu.android.view.WelcomeActivityAlias", "yawei_dark_xueqiu"),
    ("雪球", "com.xueqiu.android/com.xueqiu.android.view.WelcomeActivity", "yawei_dark_xueqiu"),
    ("雪球", "com.xueqiu.android/com.xueqiu.android.common.MainActivity", "yawei_dark_xueqiu"),
    # 国信金太阳
    ("国信金太阳", "com.guosen.android/com.guosen.android.SplashActivity", "yawei_dark_guosen"),
    ("国信金太阳", "com.guosen.android/com.guosen.android.ui.SplashActivity", "yawei_dark_guosen"),
    ("国信金太阳", "com.guosen.android/com.guosen.android.MainActivity", "yawei_dark_guosen"),
    # 同花顺期货通
    ("同花顺期货通", "com.hexin.android.futures/com.hexin.android.futures.SplashActivity", "yawei_dark_ths_futures"),
    ("同花顺期货通", "com.hexin.android.futures/com.hexin.plat.android.LogoEmptyActivity", "yawei_dark_ths_futures"),
    ("同花顺期货通", "com.hexin.plat.android.qihuotong/com.hexin.plat.android.LogoEmptyActivity", "yawei_dark_ths_futures"),
    # AlipayHK (already has hk.alipay.wallet/com.eg.android.AlipayGphone.AlipayLogin -> icon86a1b847; add LauncherActivity fallback)
    ("AlipayHK", "hk.alipay.wallet/com.alipay.mobile.quinox.LauncherActivity", "icon86a1b847"),
    # 新加坡盈立证券 (uSMART SG)
    ("新加坡盈立证券", "sg.com.usmart.trader/sg.com.usmart.trader.SplashActivity", "yawei_dark_usmart_sg"),
    ("新加坡盈立证券", "sg.com.usmart/sg.com.usmart.SplashActivity", "yawei_dark_usmart_sg"),
    ("新加坡盈立证券", "com.yxzq.sg/com.yxzq.sg.SplashActivity", "yawei_dark_usmart_sg"),
    # 富途牛牛
    ("富途牛牛", "cn.futu.trader/cn.futu.trader.launch.activity.LaunchActivity", "yawei_dark_futu"),
    ("富途牛牛", "cn.futu.trader/cn.futu.trader.MainActivity", "yawei_dark_futu"),
    ("富途牛牛", "cn.futu.trader/cn.futu.trader.SplashActivity", "yawei_dark_futu"),
    # 财联社
    ("财联社", "com.lanjinger.choiassociatedpress/com.lanjinger.choiassociatedpress.ui.splash.SplashActivity", "yawei_dark_cls"),
    ("财联社", "com.lanjinger.choiassociatedpress/com.lanjinger.choiassociatedpress.SplashActivity", "yawei_dark_cls"),
    ("财联社", "com.lanjinger.choiassociatedpress/com.lanjinger.choiassociatedpress.MainActivity", "yawei_dark_cls"),
    # 吉利汽车
    ("吉利汽车", "com.geely.consumer/com.geely.consumer.SplashActivity", "yawei_dark_geely"),
    ("吉利汽车", "com.geely.consumer/com.geely.consumer.MainActivity", "yawei_dark_geely"),
    ("吉利汽车", "com.geely.app/com.geely.app.SplashActivity", "yawei_dark_geely"),
    # Mira
    ("Mira", "ai.mirasim.app/ai.mirasim.app.MainActivity", "yawei_dark_mira"),
    ("Mira", "com.mirasim.app/com.mirasim.app.MainActivity", "yawei_dark_mira"),
    ("Mira", "app.mirasim.mira/app.mirasim.mira.MainActivity", "yawei_dark_mira"),
    # 芝麻养基 (verified directly from ~/Documents/sesame-fund)
    ("芝麻养基", "com.shuonan.yangji/com.shuonan.yangji.SesameFundActivity", "yawei_dark_sesame_fund"),
    ("芝麻养基", "com.shuonan.yangji/com.shuonan.yangji.MainActivity", "yawei_dark_sesame_fund"),
    # 弥乐 (verified directly from ~/Documents/MeloX-Android)
    ("弥乐", "com.lladlam.melox.android/com.lladlam.melox.MainActivity", "yawei_dark_melox"),
    ("弥乐", "com.lladlam.melox.android.dev/com.lladlam.melox.MainActivity", "yawei_dark_melox"),
    ("弥乐", "com.lladlam.melox.android/com.lladlam.melox.android.MainActivity", "yawei_dark_melox"),
    ("弥乐", "com.lladlam.melox.android.dev/com.lladlam.melox.android.MainActivity", "yawei_dark_melox"),
    # BiniBini / PiliPlus (verified directly from ~/Documents/PiliPlus)
    ("BiniBini", "com.example.piliplus/com.example.piliplus.MainActivity", "yawei_dark_binibini"),
    ("BiniBini", "com.example.piliplus.dev/com.example.piliplus.MainActivity", "yawei_dark_binibini"),
    ("BiniBini", "com.example.piliplus.debug/com.example.piliplus.MainActivity", "yawei_dark_binibini"),
    ("BiniBini", "com.nathannanzi.binibini/com.example.piliplus.MainActivity", "yawei_dark_binibini"),
    ("BiniBini", "com.nathannanzi.binibini/com.nathannanzi.binibini.MainActivity", "yawei_dark_binibini"),
]

def inject_before_closing_resources(path, lines_to_add):
    content = open(path, encoding="utf-8").read()
    # Skip if already patched
    if "<!-- === 雅薇暗色补全 32 款图标 === -->" in content:
        print(f"Already patched {path}, skipping injection")
        return
    idx = content.rfind("</resources>")
    assert idx != -1, f"No </resources> in {path}"
    block = "\n    <!-- === 雅薇暗色补全 32 款图标 === -->\n" + "\n".join(lines_to_add) + "\n"
    new_content = content[:idx] + block + content[idx:]
    # Validate well-formed XML
    ET.fromstring(new_content.encode("utf-8"))
    open(path, "w", encoding="utf-8").write(new_content)
    print(f"Patched & XML-validated: {path} (+{len(lines_to_add)} lines)")

# Build appfilter XML lines (avoid duplicating any exact component already present)
existing_af = open(os.path.join(UNPACKED, "assets", "appfilter.xml"), encoding="utf-8").read()
af_lines = []
for comment, comp, draw in APPFILTER_ADDITIONS:
    token = f'ComponentInfo{{{comp}}}'
    if token not in existing_af:
        af_lines.append(f'    <!--{comment}-->')
        af_lines.append(f'    <item component="{token}" drawable="{draw}" />')

inject_before_closing_resources(os.path.join(UNPACKED, "assets", "appfilter.xml"), af_lines)
inject_before_closing_resources(os.path.join(UNPACKED, "res", "xml", "appfilter.xml"), af_lines)

# Build drawable.xml lines
assets_dr_lines = [f'    <item name="{label}" drawable="yawei_dark_{key}" />' for key, label in NEW_ICONS]
res_dr_lines = [f'    <item drawable="yawei_dark_{key}" />' for key, _ in NEW_ICONS]
inject_before_closing_resources(os.path.join(UNPACKED, "assets", "drawable.xml"), assets_dr_lines)
inject_before_closing_resources(os.path.join(UNPACKED, "res", "xml", "drawable.xml"), res_dr_lines)

# Bump versionCode & versionName in apktool.yml
yml_p = os.path.join(UNPACKED, "apktool.yml")
yml = open(yml_p, encoding="utf-8").read()
yml = yml.replace("versionCode: 1\n", "versionCode: 2\n").replace("versionName: 1.0.0\n", "versionName: 1.0.1-darkpatch\n")
open(yml_p, "w", encoding="utf-8").write(yml)
print("Bumped apktool.yml to versionCode 2 / 1.0.1-darkpatch")
