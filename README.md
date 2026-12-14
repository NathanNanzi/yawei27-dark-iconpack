# 雅薇 iOS27 暗色版 · 个人定制补全图标包 (`com.shuonan.yawei27dark`)

基于「雅薇(ios27暗色版)」统一 1024×1024 Liquid Glass 深黑液态玻璃视觉体系，补全 31 款常用与自研 Android App 暗色图标，采用独立包名、0 权限与个人正式 Release 签名打包，支持 OPPO / ColorOS 桌面直接安装共存使用。

## 效果总览

![v2 全量 31 款补全图标总览](preview/icons_preview_grid_v2.png)

### v2 精修特写（满画幅暗色重构 + 纯矢量清残留）

![精修 8 款大图特写](preview/refined_8_closeup.png)

## 主要改动（v2.0.0）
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
