import os, shutil, xml.etree.ElementTree as ET

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORKDIR = os.environ.get("YAWEI_ICON_WORKDIR", os.path.join(REPO_ROOT, "work"))
UNPACKED = os.path.join(WORKDIR, "unpacked")
V3_ICONS = os.path.join(WORKDIR, "final_icons_v3")
REPO_ICONS = os.path.join(REPO_ROOT, "icons")
DRAWABLE_DIR = os.path.join(UNPACKED, "res", "drawable-nodpi")

os.makedirs(REPO_ICONS, exist_ok=True)

# 1. Replace 2 existing light/gray drawables in-place with 1024x1024 dark glass versions
INPLACE_REPLACE_V3 = {
    "keep": "icond7725da8",
    "ninebot": "icon545583ce",
}

for src_key, dst_drawable in INPLACE_REPLACE_V3.items():
    src = os.path.join(V3_ICONS, f"{src_key}.png")
    assert os.path.exists(src), f"Missing {src}"
    shutil.copy2(src, os.path.join(DRAWABLE_DIR, f"{dst_drawable}.png"))
    shutil.copy2(src, os.path.join(REPO_ICONS, f"{src_key}.png"))
    print(f"Replaced existing drawable in-place: {dst_drawable}.png <- {src_key}.png")

# 2. Add 52 new drawables with yawei_dark_ prefix
NEW_ICONS_V3 = [
    ("accounts", "Accounts"),
    ("alibaba", "Alibaba.com"),
    ("aliexpress", "AliExpress"),
    ("appshare", "AppShare"),
    ("apkpure", "APKPure"),
    ("arts_culture", "Arts & Culture"),
    ("authenticator", "Authenticator"),
    ("aliyun", "阿里云"),
    ("aiwanji", "爱玩机工具箱"),
    ("bdv_volleyball", "BDV 排球记分"),
    ("bili_play", "Bili Play"),
    ("boc_pay", "BoC Pay+"),
    ("bochk", "BOCHK 中银香港"),
    ("business_suite", "Business Suite"),
    ("bj_gjj", "北京公积金"),
    ("std_scoreboard", "标准计分器"),
    ("watchface_tool", "表盘自定义工具"),
    ("cosav", "cosav"),
    ("carrier_ims", "Carrier IMS"),
    ("clash", "Clash"),
    ("creators_app", "Creators' App"),
    ("find_hub", "查找中心"),
    ("dhizuku", "Dhizuku"),
    ("dock_wallpaper", "Dock 壁纸"),
    ("dshan", "DSHAN"),
    ("daxiang_bank", "大象银行"),
    ("flclash", "FlClash"),
    ("fdroid", "F-Droid"),
    ("tomato_todo", "番茄 ToDo"),
    ("fanqie_writer", "番茄作家助手"),
    ("fanhua_theater", "繁花剧场"),
    ("gkd", "GKD"),
    ("grok_bot", "Grok Bot"),
    ("gtjx", "国铁吉讯"),
    ("brevent", "黑阈"),
    ("huluxia", "葫芦侠"),
    ("heytap_toolbox", "欢太工具箱"),
    ("hsbc_cn", "汇丰银行"),
    ("ios27_preview", "iOS27·尝鲜"),
    ("ibkr", "IBKR Mobile"),
    ("imaging_edge", "Imaging Edge"),
    ("ios_hd", "IOS 高清"),
    ("ios26_std", "IOS26-标准版"),
    ("jmcomic3", "JMComic3"),
    ("geely_drive", "吉利行车助手"),
    ("minimal_inventory", "极简记物"),
    ("jishiban_old", "冀时办(政务)"),
    ("jishiban_new", "冀时办(生活)"),
    ("metronome_cat", "节拍器 Cat"),
    ("fund_estimator", "净值估算助手"),
    ("kaipanla", "开盘啦"),
    ("coze", "扣子"),
]

for key, label in NEW_ICONS_V3:
    src = os.path.join(V3_ICONS, f"{key}.png")
    assert os.path.exists(src), f"Missing {src}"
    dst_name = f"yawei_dark_{key}"
    shutil.copy2(src, os.path.join(DRAWABLE_DIR, f"{dst_name}.png"))
    shutil.copy2(src, os.path.join(REPO_ICONS, f"{key}.png"))
print(f"Copied {len(NEW_ICONS_V3)} new v3 1024x1024 drawables to res/drawable-nodpi/ and icons/")

# 3. Comprehensive ComponentInfo mappings (v3 additions + v2 missing Activity fixes)
APPFILTER_V3 = [
    # --- v2 映射增补修复：贝壳租房 & 国信金太阳 ---
    ("贝壳租房", "com.ke.zufang/com.ke.zufang.SplashActivity", "yawei_dark_beike_rent"),
    ("贝壳租房", "com.ke.zufang/com.ke.zufang.MainActivity", "yawei_dark_beike_rent"),
    ("贝壳租房", "com.ke.zufang/com.ke.rent.SplashActivity", "yawei_dark_beike_rent"),
    ("贝壳租房", "com.lianjia.beike.rent/com.lianjia.beike.rent.SplashActivity", "yawei_dark_beike_rent"),
    ("贝壳租房", "com.lianjia.beike.rent/com.lianjia.beike.rent.MainActivity", "yawei_dark_beike_rent"),
    ("贝壳租房", "com.ke.qingxiang/com.ke.qingxiang.SplashActivity", "yawei_dark_beike_rent"),
    ("贝壳租房", "com.ke.qingxiang/com.ke.qingxiang.MainActivity", "yawei_dark_beike_rent"),
    ("国信金太阳", "com.guosen.android/com.guosen.android.activity.SplashActivity", "yawei_dark_guosen"),
    ("国信金太阳", "com.guosen.android/com.guosen.android.main.MainActivity", "yawei_dark_guosen"),
    ("国信金太阳", "com.guosen.android/com.guosen.android.main.SplashActivity", "yawei_dark_guosen"),
    ("国信金太阳", "com.guosen.android/com.guosen.android.launch.SplashActivity", "yawei_dark_guosen"),
    ("国信金太阳", "com.guosen.android/com.guosen.android.welcome.WelcomeActivity", "yawei_dark_guosen"),
    ("国信金太阳", "com.guosen.android/com.guosen.android.ui.WelcomeActivity", "yawei_dark_guosen"),
    ("国信金太阳", "com.guosen.android.hk/com.guosen.android.SplashActivity", "yawei_dark_guosen"),

    # --- Keep & 九号出行 (in-place replaced + alias additions) ---
    ("Keep", "com.gotokeep.keep/com.gotokeep.keep.splash.alias.SplashAlias4Activity", "icond7725da8"),
    ("Keep", "com.gotokeep.keep/com.gotokeep.keep.splash.alias.SplashAlias1Activity", "icond7725da8"),
    ("Keep", "com.gotokeep.keep/com.gotokeep.keep.splash.alias.SplashAlias2Activity", "icond7725da8"),
    ("Keep", "com.gotokeep.keep/com.gotokeep.keep.splash.alias.SplashAlias3Activity", "icond7725da8"),
    ("九号出行", "com.ninebot.segway/cn.ninebot.ninebot.mainshell.SplashActivity", "icon545583ce"),

    # --- 52 New v3 Apps ---
    ("Accounts", "com.android.settings/com.android.settings.Settings$AccountDashboardActivity", "yawei_dark_accounts"),
    ("Accounts", "com.excelliance.multiaccount/com.excelliance.kxqp.ui.StartActivity", "yawei_dark_accounts"),
    ("Accounts", "com.excelliance.multiaccounts/com.excelliance.kxqp.ui.StartActivity", "yawei_dark_accounts"),

    ("Alibaba.com", "com.alibaba.intl.android.apps.poseidon/com.alibaba.intl.android.apps.poseidon.app.activity.ActivityMainMaterial", "yawei_dark_alibaba"),
    ("Alibaba.com", "com.alibaba.intl.android.apps.poseidon/com.alibaba.intl.android.apps.poseidon.ui.ActSplash", "yawei_dark_alibaba"),

    ("AliExpress", "com.alibaba.aliexpresshd/com.aliexpress.app.FirstActivity", "yawei_dark_aliexpress"),
    ("AliExpress", "com.alibaba.aliexpresshd/com.aliexpress.module.home.MainActivity", "yawei_dark_aliexpress"),
    ("AliExpress", "com.alibaba.aliexpresshd/com.alibaba.aliexpresshd.home.ui.MainActivity", "yawei_dark_aliexpress"),
    ("AliExpress", "com.alibaba.aliexpresshd/com.alibaba.aliexpresshd.module.home.MainActivity", "yawei_dark_aliexpress"),
    ("AliExpress", "com.alibaba.aliexpresshd/com.alibaba.aliexpresshd.module.home.SplashActivity", "yawei_dark_aliexpress"),

    ("AppShare", "info.muge.appshare/info.muge.appshare.launcher0", "yawei_dark_appshare"),
    ("AppShare", "info.muge.appshare/info.muge.appshare.view.main.MainActivity", "yawei_dark_appshare"),
    ("AppShare", "com.tl.appshare/com.tl.appshare.MainActivity", "yawei_dark_appshare"),
    ("AppShare", "com.taskmanager.appshare/com.taskmanager.appshare.MainActivity", "yawei_dark_appshare"),

    ("APKPure", "com.apkpure.aegon/com.apkpure.aegon.main.activity.SplashActivity", "yawei_dark_apkpure"),
    ("APKPure", "com.apkpure.aegon/com.apkpure.aegon.activities.SplashActivity", "yawei_dark_apkpure"),
    ("APKPure", "com.apkpure.aegon/com.apkpure.aegon.activities.MainFrameActivity", "yawei_dark_apkpure"),
    ("APKPure", "com.apkpure.aegon/com.apkpure.aegon.main.activity.FirstSeemPageActivity", "yawei_dark_apkpure"),
    ("APKPure", "com.apkpure.installer/com.apkpure.installer.MainActivity", "yawei_dark_apkpure"),

    ("Arts & Culture", "com.google.android.apps.cultural/com.google.android.apps.cultural.flutter.HomeFlutterActivity", "yawei_dark_arts_culture"),
    ("Arts & Culture", "com.google.android.apps.cultural/com.google.android.apps.cultural.stella.activity.MainActivity", "yawei_dark_arts_culture"),
    ("Arts & Culture", "com.google.android.apps.cultural/com.google.android.apps.cultural.web.WebViewActivity", "yawei_dark_arts_culture"),

    ("Authenticator", "com.azure.authenticator/com.azure.authenticator.ui.LaunchActivity", "yawei_dark_authenticator"),
    ("Authenticator", "com.azure.authenticator/com.azure.authenticator.ui.MainActivity", "yawei_dark_authenticator"),

    ("阿里云", "com.alibaba.aliyun/com.alibaba.aliyun.MainActivity", "yawei_dark_aliyun"),
    ("阿里云", "com.alibaba.aliyun/com.alibaba.aliyun.SplashActivity", "yawei_dark_aliyun"),
    ("阿里云", "com.alibaba.aliyun/com.alibaba.aliyun.welcome.WelcomeActivity", "yawei_dark_aliyun"),
    ("阿里云", "com.alibaba.aliyun/com.aliyun.console.MainActivity", "yawei_dark_aliyun"),

    ("爱玩机工具箱", "com.byyoung.setting/com.byyoung.setting.MainActivity", "yawei_dark_aiwanji"),
    ("爱玩机工具箱", "com.byyoung.setting/com.byyoung.setting.WelcomeActivity", "yawei_dark_aiwanji"),
    ("爱玩机工具箱", "com.byyoung.setting/com.byyoung.setting.ui.SplashActivity", "yawei_dark_aiwanji"),

    ("BDV 排球记分", "it.censa.scoreboardvolleyball/it.censa.scoreboardvolleyball.MainActivity", "yawei_dark_bdv_volleyball"),
    ("BDV 排球记分", "it.censa.scoreboardvolleyball/it.censa.scoreboardvolleyball.SplashActivity", "yawei_dark_bdv_volleyball"),

    ("Bili Play", "com.bilibili.bilipai/com.bilibili.bilipai.MainActivity", "yawei_dark_bili_play"),
    ("Bili Play", "com.bstar.intl/com.bstar.intl.MainActivity", "yawei_dark_bili_play"),
    ("Bili Play", "com.bstar.intl/com.bilibili.app.in.MainActivity", "yawei_dark_bili_play"),

    ("BoC Pay+", "com.bochk.bocpay/com.bochk.bocpay.SplashActivity", "yawei_dark_boc_pay"),
    ("BoC Pay+", "com.bochk.bocpay/com.bochk.bocpay.MainActivity", "yawei_dark_boc_pay"),
    ("BoC Pay+", "com.bochk.bocpay/com.bochk.bocpay.ui.SplashActivity", "yawei_dark_boc_pay"),
    ("BoC Pay+", "com.bochk.bocpay/com.bochk.main.SplashActivity", "yawei_dark_boc_pay"),

    ("BOCHK 中银香港", "com.bochk.app.aos/com.bochk.main.SplashActivity", "yawei_dark_bochk"),
    ("BOCHK 中银香港", "com.bochk.app.aos/com.bochk.main.Default", "yawei_dark_bochk"),
    ("BOCHK 中银香港", "com.bochk.app.aos/com.bochk.main.AppIcon3", "yawei_dark_bochk"),
    ("BOCHK 中银香港", "com.bochk.app.aos/com.bochk.main.AppIcon5", "yawei_dark_bochk"),

    ("Business Suite", "com.facebook.pages.app/com.facebook.pages.app.auth.PagesManagerLoginActivity", "yawei_dark_business_suite"),
    ("Business Suite", "com.facebook.pages.app/com.facebook.pages.app.activity.PagesManagerLoginActivity", "yawei_dark_business_suite"),

    ("北京公积金", "cn.gov.bjgjj.gjjapp/cn.gov.bjgjj.gjjapp.SplashActivity", "yawei_dark_bj_gjj"),
    ("北京公积金", "cn.gov.bjgjj.gjjapp/cn.gov.bjgjj.gjjapp.MainActivity", "yawei_dark_bj_gjj"),
    ("北京公积金", "cn.gov.bjgjj.gjjapp/cn.gov.bjgjj.gjjapp.ui.SplashActivity", "yawei_dark_bj_gjj"),

    ("标准计分器", "com.yuanli.mvpcounter/com.yuanli.mvpcounter.MainActivity", "yawei_dark_std_scoreboard"),
    ("标准计分器", "com.yuanli.mvpcounter/com.yuanli.mvpcounter.SplashActivity", "yawei_dark_std_scoreboard"),

    ("表盘自定义工具", "tech.pingx.watchface/tech.pingx.watchface.MainActivity", "yawei_dark_watchface_tool"),
    ("表盘自定义工具", "tech.pingx.watchface/tech.pingx.watchface.SplashActivity", "yawei_dark_watchface_tool"),
    ("表盘自定义工具", "tech.pingx.watchface/tech.pingx.watchface.ui.MainActivity", "yawei_dark_watchface_tool"),

    ("cosav", "delta.comic.plugin.cosav/delta.comic.plugin.cosav.MainActivity", "yawei_dark_cosav"),
    ("cosav", "com.cosav.app/com.cosav.app.MainActivity", "yawei_dark_cosav"),

    ("Carrier IMS", "com.github.ryfinez.carrierims/com.github.ryfinez.carrierims.MainActivity", "yawei_dark_carrier_ims"),
    ("Carrier IMS", "dev.bluehouse.enablevolte/dev.bluehouse.enablevolte.HomeActivity", "yawei_dark_carrier_ims"),
    ("Carrier IMS", "dev.bluehouse.enablevolte/dev.bluehouse.enablevolte.MainActivity", "yawei_dark_carrier_ims"),

    ("Clash", "com.github.kr328.clash/com.github.kr328.clash.MainActivity", "yawei_dark_clash"),
    ("Clash", "com.github.kr328.clash.foss/com.github.kr328.clash.MainActivity", "yawei_dark_clash"),

    ("Creators' App", "jp.co.sony.ips.portalapp/jp.co.sony.ips.portalapp.MainActivity", "yawei_dark_creators_app"),
    ("Creators' App", "jp.co.sony.ips.portalapp/jp.co.sony.ips.portalapp.SplashActivity", "yawei_dark_creators_app"),
    ("Creators' App", "jp.co.sony.ips.portalapp/jp.co.sony.ips.portalapp.ui.SplashActivity", "yawei_dark_creators_app"),

    ("查找中心", "com.google.android.apps.adm/com.google.android.apps.adm.activities.MainActivity", "yawei_dark_find_hub"),
    ("查找中心", "com.google.android.apps.adm/com.google.android.apps.adm.MainActivity", "yawei_dark_find_hub"),
    ("查找中心", "com.google.android.apps.adm/com.google.android.apps.adm.LicenseActivity", "yawei_dark_find_hub"),

    ("Dhizuku", "com.rosan.dhizuku/com.rosan.dhizuku.ui.activity.SettingsActivity", "yawei_dark_dhizuku"),
    ("Dhizuku", "com.rosan.dhizuku/com.rosan.dhizuku.MainActivity", "yawei_dark_dhizuku"),

    ("Dock 壁纸", "com.dock.wallpaper/com.dock.wallpaper.MainActivity", "yawei_dark_dock_wallpaper"),
    ("Dock 壁纸", "com.shuonan.dockwallpaper/com.shuonan.dockwallpaper.MainActivity", "yawei_dark_dock_wallpaper"),

    ("DSHAN", "com.chiyang.dshan/com.chiyang.dshan.MainActivity", "yawei_dark_dshan"),
    ("DSHAN", "com.dshan.app/com.dshan.app.MainActivity", "yawei_dark_dshan"),

    ("大象银行", "com.elebank.app/com.elebank.app.MainActivity", "yawei_dark_daxiang_bank"),
    ("大象银行", "com.elebank.app/com.elebank.app.SplashActivity", "yawei_dark_daxiang_bank"),

    ("FlClash", "com.follow.clash/com.follow.clash.MainActivity", "yawei_dark_flclash"),

    ("F-Droid", "org.fdroid.fdroid/org.fdroid.fdroid.views.main.MainActivity", "yawei_dark_fdroid"),
    ("F-Droid", "org.fdroid.fdroid/org.fdroid.MainActivity", "yawei_dark_fdroid"),
    ("F-Droid", "org.fdroid.fdroid/org.fdroid.fdroid.FDroid", "yawei_dark_fdroid"),
    ("F-Droid", "org.fdroid.fdroid/org.fdroid.IconActivity", "yawei_dark_fdroid"),

    ("番茄 ToDo", "com.plan.kot32.tomatotime/com.plan.kot32.tomatotime.activity.SplashActivity", "yawei_dark_tomato_todo"),
    ("番茄 ToDo", "com.plan.kot32.tomatotime/com.plan.kot32.tomatotime.MainActivity", "yawei_dark_tomato_todo"),
    ("番茄 ToDo", "com.chengmi.signin/com.chengmi.signin.SplashActivity", "yawei_dark_tomato_todo"),

    ("番茄作家助手", "com.bytedance.writer_assistant_flutter/com.bytedance.writer_assistant_flutter.MainActivity", "yawei_dark_fanqie_writer"),
    ("番茄作家助手", "com.dragon.writer/com.dragon.writer.SplashActivity", "yawei_dark_fanqie_writer"),
    ("番茄作家助手", "com.dragon.writer/com.dragon.writer.MainActivity", "yawei_dark_fanqie_writer"),

    ("繁花剧场", "com.dzhong.fhjc/com.dzhong.fhjc.SplashActivity", "yawei_dark_fanhua_theater"),
    ("繁花剧场", "com.dzhong.fhjc/com.dzhong.fhjc.MainActivity", "yawei_dark_fanhua_theater"),
    ("繁花剧场", "com.dianzhong.fhjc/com.dianzhong.fhjc.SplashActivity", "yawei_dark_fanhua_theater"),

    ("GKD", "li.songe.gkd/li.songe.gkd.MainActivity", "yawei_dark_gkd"),
    ("GKD", "li.songe.gkd/li.gkd.app.MainActivity", "yawei_dark_gkd"),

    ("Grok Bot", "ai.x.grok.bot/ai.x.grok.bot.MainActivity", "yawei_dark_grok_bot"),
    ("Grok Bot", "com.grok.bot/com.grok.bot.MainActivity", "yawei_dark_grok_bot"),

    ("国铁吉讯", "com.crgt.ilife/com.crgt.ilife.splash.SplashActivity", "yawei_dark_gtjx"),
    ("国铁吉讯", "com.crgt.ilife/com.crgt.ilife.ui.SplashActivity", "yawei_dark_gtjx"),
    ("国铁吉讯", "com.crgt.ilife/com.crgt.ilife.MainActivity", "yawei_dark_gtjx"),

    ("黑阈", "me.piebridge.brevent/me.piebridge.brevent.ui.BreventActivity", "yawei_dark_brevent"),

    ("葫芦侠", "com.bj.xuexi.huluxia/com.bj.xuexi.huluxia.MainActivity", "yawei_dark_huluxia"),
    ("葫芦侠", "com.bj.xuexi.huluxia/com.bj.xuexi.huluxia.SplashActivity", "yawei_dark_huluxia"),
    ("葫芦侠", "com.huluxia.gametools/com.huluxia.gametools.ui.SplashActivity", "yawei_dark_huluxia"),
    ("葫芦侠", "com.huluxia.gametools/com.huluxia.gametools.MainActivity", "yawei_dark_huluxia"),

    ("欢太工具箱", "com.xianbei.app/com.xianbei.app.MainActivity", "yawei_dark_heytap_toolbox"),
    ("欢太工具箱", "com.xianbei.app/com.xianbei.app.SplashActivity", "yawei_dark_heytap_toolbox"),

    ("汇丰银行", "cn.com.hsbc.hsbcchina/com.hsbc.mobilebanking.splash.SplashActivity", "yawei_dark_hsbc_cn"),
    ("汇丰银行", "cn.com.hsbc.hsbcchina/cn.com.hsbc.hsbcchina.SplashActivity", "yawei_dark_hsbc_cn"),
    ("汇丰银行", "hk.com.hsbc.hsbchkmobilebanking/com.hsbc.mobilebanking.splash.SplashActivity", "yawei_dark_hsbc_cn"),

    ("iOS27·尝鲜", "com.yawei.ios27.dark/cn.ommiao.iconpacktemplate.SplashActivity", "yawei_dark_ios27_preview"),
    ("iOS27·尝鲜", "com.yawei.ios27/cn.ommiao.iconpacktemplate.SplashActivity", "yawei_dark_ios27_preview"),

    ("IBKR Mobile", "atws.app/atws.activity.launcher.LauncherActivity", "yawei_dark_ibkr"),
    ("IBKR Mobile", "atws.app/tws.activity.launcher.LauncherActivity", "yawei_dark_ibkr"),
    ("IBKR Mobile", "com.ibkr.gt.app/com.ibkr.gt.activity.launcher.LauncherActivity", "yawei_dark_ibkr"),

    ("Imaging Edge", "com.sony.playmemories.mobile/com.sony.playmemories.mobile.splash.SplashActivity", "yawei_dark_imaging_edge"),
    ("Imaging Edge", "jp.co.sony.playmemoriesmobile.proremote/jp.co.sony.playmemoriesmobile.proremote.ui.main.activities.MainActivity", "yawei_dark_imaging_edge"),

    ("IOS 高清", "com.yawei.ios27.hd/cn.ommiao.iconpacktemplate.SplashActivity", "yawei_dark_ios_hd"),
    ("IOS26-标准版", "com.yawei.ios26/cn.ommiao.iconpacktemplate.SplashActivity", "yawei_dark_ios26_std"),

    ("JMComic3", "com.JMComic3.app/com.JMComic3.app.MainActivity", "yawei_dark_jmcomic3"),
    ("JMComic3", "com.jiaohua_browser/com.jiaohua_browser.MainActivity", "yawei_dark_jmcomic3"),

    ("吉利行车助手", "com.geely.drive/com.geely.drive.MainActivity", "yawei_dark_geely_drive"),
    ("吉利行车助手", "com.geely.drive/com.geely.drive.SplashActivity", "yawei_dark_geely_drive"),
    ("吉利行车助手", "com.geely.dvr/com.geely.dvr.MainActivity", "yawei_dark_geely_drive"),

    ("极简记物", "com.looptry.guiwu/com.looptry.guiwu.MainActivity", "yawei_dark_minimal_inventory"),
    ("极简记物", "com.looptry.guiwu/com.looptry.guiwu.SplashActivity", "yawei_dark_minimal_inventory"),

    ("冀时办(政务)", "com.hanweb.android.hebeijishiban.activity/com.hanweb.android.hebeijishiban.activity.SplashActivity", "yawei_dark_jishiban_old"),
    ("冀时办(政务)", "com.hanweb.android.hebeijishiban.activity/com.hanweb.android.hebeijishiban.activity.MainActivity", "yawei_dark_jishiban_old"),
    ("冀时办(生活)", "com.szjiyun.jsbapp.android/com.szjiyun.jsbapp.android.SplashActivity", "yawei_dark_jishiban_new"),
    ("冀时办(生活)", "com.szjiyun.jsbapp.android/com.szjiyun.jsbapp.android.MainActivity", "yawei_dark_jishiban_new"),

    ("节拍器 Cat", "com.liubowang.metronome/com.example.liusheng.metronome.appBase.SplashActivity", "yawei_dark_metronome_cat"),
    ("节拍器 Cat", "com.liubowang.metronome/com.liubowang.metronome.MainActivity", "yawei_dark_metronome_cat"),

    ("净值估算助手", "com.shuonan.fundestimator/com.shuonan.fundestimator.MainActivity", "yawei_dark_fund_estimator"),
    ("净值估算助手", "com.fund.estimator/com.fund.estimator.MainActivity", "yawei_dark_fund_estimator"),

    ("开盘啦", "com.aiyu.kaipanla/com.aiyu.kaipanla.ui.activity.SplashActivity", "yawei_dark_kaipanla"),
    ("开盘啦", "com.aiyu.kaipanla/com.aiyu.kaipanla.SplashActivity", "yawei_dark_kaipanla"),
    ("开盘啦", "com.aiyu.kaipanla/com.aiyu.kaipanla.MainActivity", "yawei_dark_kaipanla"),

    ("扣子", "com.coze.bot/com.coze.bot.MainActivity", "yawei_dark_coze"),
    ("扣子", "com.bytedance.coze/com.bytedance.coze.MainActivity", "yawei_dark_coze"),
    ("扣子", "com.coze.cn/com.coze.cn.MainActivity", "yawei_dark_coze"),
    ("扣子", "com.larus.coze/com.larus.coze.MainActivity", "yawei_dark_coze"),
]

MARKER_V3 = "<!-- === 雅薇暗色补全 v3.0 (54款新增/替换 + v2映射增补) === -->"


def inject_block(path, lines_to_add):
    content = open(path, encoding="utf-8").read()
    # Idempotent: replace existing v3 block if present
    if MARKER_V3 in content:
        start = content.index(MARKER_V3)
        end = content.rfind("</resources>")
        content = content[:start].rstrip() + "\n" + content[end:]
    idx = content.rfind("</resources>")
    assert idx != -1, f"No </resources> in {path}"
    block = f"\n    {MARKER_V3}\n" + "\n".join(lines_to_add) + "\n"
    new_content = content[:idx] + block + content[idx:]
    ET.fromstring(new_content.encode("utf-8"))
    open(path, "w", encoding="utf-8").write(new_content)
    print(f"Patched & validated XML: {path}")


appfilter_lines = [
    f'    <item component="ComponentInfo{{{comp}}}" drawable="{drw}" />'
    for _, comp, drw in APPFILTER_V3
]
drawable_lines = [
    f'    <item drawable="yawei_dark_{key}" />'
    for key, _ in NEW_ICONS_V3
]

for rel in ("assets/appfilter.xml", "res/xml/appfilter.xml"):
    p = os.path.join(UNPACKED, rel)
    if os.path.exists(p):
        inject_block(p, appfilter_lines)

for rel in ("assets/drawable.xml", "res/xml/drawable.xml"):
    p = os.path.join(UNPACKED, rel)
    if os.path.exists(p):
        inject_block(p, drawable_lines)

# Sync updated XMLs to repo config/
shutil.copy2(os.path.join(UNPACKED, "assets", "appfilter.xml"), os.path.join(REPO_ROOT, "config", "appfilter.xml"))
shutil.copy2(os.path.join(UNPACKED, "assets", "drawable.xml"), os.path.join(REPO_ROOT, "config", "drawable.xml"))

# Bump apktool.yml versionCode / versionName to 3.0.0
yml_path = os.path.join(UNPACKED, "apktool.yml")
yml = open(yml_path, encoding="utf-8").read()
yml = yml.replace("versionCode: 20261215", "versionCode: 20261216").replace("versionName: 2.0.0", "versionName: 3.0.0")
open(yml_path, "w", encoding="utf-8").write(yml)
print("Bumped apktool.yml to versionName 3.0.0 (versionCode 20261216)")
print(f"Done! Injected {len(APPFILTER_V3)} ComponentInfo mappings and {len(NEW_ICONS_V3)} new drawables + {len(INPLACE_REPLACE_V3)} in-place replacements.")
