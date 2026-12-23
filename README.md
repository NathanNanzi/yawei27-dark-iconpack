# 雅薇 iOS27 暗色版 · 个人定制补全图标包 (`com.shuonan.yawei27dark`)

基于「雅薇(ios27暗色版)」统一 1024×1024 Liquid Glass 深黑液态玻璃视觉体系，累计补全 **85 款**常用与自研 Android App 暗色图标，采用独立包名、0 权限与签名打包，支持 OPPO / ColorOS 桌面直接安装共存使用。

## 效果总览

### v3.0.0 新增 / 替换 54 款暗色图标总览（A–K 段全量补齐）

![v3 新增 54 款补全图标总览](preview/icons_preview_grid_v3.png)

### v2.0.0 首批 31 款补全图标总览

![v2 全量 31 款补全图标总览](preview/icons_preview_grid_v2.png)

### v2 精修特写（满画幅暗色重构 + 纯矢量清残留）

![精修 8 款大图特写](preview/refined_8_closeup.png)

## 版本更新记录

### v3.2.0（2026-12-24）
- **新增 2 款 1024×1024 深黑液态玻璃图标**（累计已补全 87 款）：
  - **Antigravity** (`com.google.android.apps.antigravity`)：深黑液态玻璃底板 + 多彩发光拱形 A 标志。
  - **Suflyor** (`com.olerast.suflyor` / `.debug`)：纯矢量重绘深黑液态玻璃底板 + 琥珀金黄逐行渐变提词器图标。

![v3.2.0 新增 Antigravity 与 Suflyor 图标预览](preview/icons_preview_v3_2.png)

### v3.1.1（2026-12-15）
- **新增 DeepMusic 图标适配**：直接匹配源码 Manifest 精确组件（`com.deepmusic.android` / `com.deepmusic.android.dev` → `com.lladlam.melox.MainActivity`），复用 Apple Music 暗色液态玻璃图标（`icona1900d68`）。

### v3.1.0（2026-12-15）
- **实机 ADB 全量精确对齐（+60 条真实 `ComponentInfo`）**：
  - 自动修复 **37 款** 同包名但启动 Activity 变更导致未自动替换的应用（涵盖国信金太阳、开盘啦、阿里云、BoC Pay+、番茄作家助手、爱玩机工具箱、国铁吉讯、繁花剧场、Mira、BiniBini、糯雪宠物、泊寓、财联社、吉利汽车、同花顺期货通、iDaily、Muse、葫芦侠、冀时办、汇丰银行、Creators' App、表盘自定义工具、住小帮、相寓，以及原包内 Apple Music、蚂蚁财富、多邻国、哈啰、花小猪、学信网、全民K歌、X、ima、OPPO 翻译等）。
  - 精准修正 **23 条** 真实包名映射（涵盖 Accounts、小丑牌 BalAtro、BDV 排球记分、Bili Play、Carrier IMS、cosav、扣子、大象银行、Dock 壁纸、DSHAN、净值估算助手、吉利行车助手、标准计分器、新加坡盈立证券、JMComic3 及本机图标包本体）。
  - 手机实机精确命中率由 `271/450` 提升至 **`331/450`**，支持在 v3.0.0 上直接覆盖升级。

### v3.0.0（2026-12-15）
- **新增 / 替换 54 款 1024×1024 深黑液态玻璃图标（覆盖应用抽屉 A–K 段全部未适配应用）**：
  - **原地替换原包浅色/灰底旧图（2 款）**：Keep、九号出行
  - **新增暗色液态玻璃图标（52 款）**：Accounts、Alibaba.com、AliExpress、AppShare、APKPure、Arts & Culture、Authenticator、阿里云、爱玩机工具箱、BDV 排球记分、Bili Play、BoC Pay+、BOCHK 中银香港、Business Suite、北京公积金、标准计分器、表盘自定义工具、cosav、Carrier IMS、Clash、Creators' App、查找中心、Dhizuku、Dock 壁纸、DSHAN、大象银行、FlClash、F-Droid、番茄 ToDo、番茄作家助手、繁花剧场、GKD、Grok Bot、国铁吉讯、黑阈、葫芦侠、欢太工具箱、汇丰银行、iOS27·尝鲜、IBKR Mobile、Imaging Edge、IOS 高清、IOS26-标准版、JMComic3、吉利行车助手、极简记物、冀时办(政务)、冀时办(生活)、节拍器 Cat、净值估算助手、开盘啦、扣子
- **映射修复**：为 v2 中未命中的 `贝壳租房`、`国信金太阳` 增补多组包名与启动 Activity（本次共新增 156 条 `ComponentInfo` 映射）。
- **视觉质检**：引入圆角安全遮罩与连通域滤波彻底清除四角噪点，并对 20 款重点图标完成矢量重绘与两轮视觉验收。

### v2.0.0
- **新增 / 替换 31 款 1024×1024 暗色液态玻璃图标**（已移除本身即为黑底的 Grok Bot）：
  - **原地替换原包未暗色化旧图（4 款）**：Shizuku、AlipayHK、哔哩哔哩漫画、第五人格（含网易官服映射）
  - **自研 App（3 款，源码 Manifest 精准核对）**：芝麻养基（满画幅暗色重绘）、弥乐 MeloX、BiniBini (PiliPlus)
  - **第三方 App（24 款）**：雹、客路旅行、相寓、泊寓、贝壳租房、住小帮、Home Assistant、小佩宠物、iDaily、Kazumi、糯雪宠物、小丑牌 BalAtro、云·原神、Muse、Discord、新浪财经、雪球、国信金太阳、同花顺期货通、新加坡盈立证券、富途牛牛、财联社、吉利汽车、Mira
- **安装防拦截净化**：
  - 独立包名：`com.shuonan.yawei27dark`（与原包共存，无需卸载原包）
  - 纯净 **0 权限**（已移除 `INTERNET` 与 `QUERY_ALL_PACKAGES`）
  - 专属 RSA 2048 正式 Release 签名（v1 + v2 + v3）+ `zipalign` 对齐

## 安装方法
1. 前往 [Releases](https://github.com/NathanNanzi/yawei27-dark-iconpack/releases/latest) 下载最新 APK 安装包。
2. 安装完成后，在 OPPO / ColorOS 桌面长按空白处 → **图标** → 选择 **雅薇27暗色(定制版)** 即可生效。
