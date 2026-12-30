#!/usr/bin/env python3
"""把 GuoDuo app 源码打成可编进 Gnoix 插件 framework 的形态。

用法: python3 scripts/patch_guoduo.py GuoDuoSrc
补丁（每处都校验命中次数，上游改了结构就让构建直接失败，别悄悄编出坏包）:
1. 去掉 @main（插件没有自己的 App 入口，入口是 GuoDuoPluginEntry.register）。
2. hgcore.js / 字体 / Assets.car 图片改从插件 framework bundle 加载。
3. 版本号、核心热更基线从插件 framework 的 Info.plist 读取。
4. LVCore 改为 import CLvguo（framework 不支持 bridging header，改用 module map）。
5. 根级底栏/胶囊避让 Gnoix 浮动底栏，全屏播放页仍按原布局。
"""
import pathlib
import sys

root = pathlib.Path(sys.argv[1]) / "HongGuo"
assert root.is_dir(), f"not found: {root}"
total = {}


def patch(rel: str, old: str, new: str, expect: int) -> None:
    path = root / rel
    text = path.read_text(encoding="utf-8")
    count = text.count(old)
    assert count == expect, f"{rel}: expected {expect} x {old!r}, found {count}"
    path.write_text(text.replace(old, new), encoding="utf-8")
    total[rel] = total.get(rel, 0) + count


# 1. 去掉 @main
patch("App/HongGuoApp.swift", "@main\nstruct HongGuoApp", "struct HongGuoApp", 1)

# 2. 资源从插件 framework bundle 加载
patch("Core/HGCore.swift",
      'Bundle.main.url(forResource: "hgcore", withExtension: "js")',
      'Bundle.guoduoPlugin.url(forResource: "hgcore", withExtension: "js")', 1)
patch("Core/HGCoreUpdater.swift",
      'Bundle.main.url(forResource: "hgcore", withExtension: "js")',
      'Bundle.guoduoPlugin.url(forResource: "hgcore", withExtension: "js")', 1)
patch("UI/HGShelfHome.swift",
      'Bundle.main.url(forResource: "MaShanZheng-Regular", withExtension: "ttf")',
      'Bundle.guoduoPlugin.url(forResource: "MaShanZheng-Regular", withExtension: "ttf")', 1)
patch("UI/HGUpdateViews.swift", 'Image("FamilyGuoDuo")', 'Image("FamilyGuoDuo", bundle: .guoduoPlugin)', 1)
patch("UI/HGHomeView.swift", 'Image("AppLogo")', 'Image("AppLogo", bundle: .guoduoPlugin)', 1)
patch("UI/HGMineView.swift", 'Image("AppLogo")', 'Image("AppLogo", bundle: .guoduoPlugin)', 1)
patch("UI/ODDouyinAccount.swift", 'UIImage(named: b)',
      'UIImage(named: b, in: .guoduoPlugin, compatibleWith: nil)', 1)
patch("UI/ODDouyinAccount.swift", 'Image(b)', 'Image(b, bundle: .guoduoPlugin)', 1)

# 3. 版本 / 热更基线读插件 framework 的 Info.plist
patch("Core/HGCoreUpdater.swift",
      'Bundle.main.infoDictionary?["CFBundleVersion"]',
      'Bundle.guoduoPlugin.infoDictionary?["CFBundleVersion"]', 1)
patch("Core/HGCoreUpdater.swift",
      'Bundle.main.infoDictionary?["HGCoreHotBase"]',
      'Bundle.guoduoPlugin.infoDictionary?["HGCoreHotBase"]', 1)
patch("Core/HGUpdateChecker.swift",
      'Bundle.main.infoDictionary?["CFBundleShortVersionString"]',
      'Bundle.guoduoPlugin.infoDictionary?["CFBundleShortVersionString"]', 1)
patch("Core/HGUpdateChecker.swift",
      'Bundle.main.infoDictionary?["CFBundleVersion"]',
      'Bundle.guoduoPlugin.infoDictionary?["CFBundleVersion"]', 1)
patch("UI/FCFeedback.swift",
      'Bundle.main.infoDictionary?["CFBundleShortVersionString"]',
      'Bundle.guoduoPlugin.infoDictionary?["CFBundleShortVersionString"]', 1)
patch("UI/FCFeedback.swift",
      'Bundle.main.infoDictionary?["CFBundleVersion"]',
      'Bundle.guoduoPlugin.infoDictionary?["CFBundleVersion"]', 1)
patch("UI/ODNotices.swift",
      'Bundle.main.infoDictionary?["CFBundleShortVersionString"]',
      'Bundle.guoduoPlugin.infoDictionary?["CFBundleShortVersionString"]', 1)

# 4. C 模块导入
patch("Core/LVCore.swift", "import UIKit", "import UIKit\nimport CLvguo", 1)


# 5. 宿主（Gnoix）底栏避让：给根级底栏/胶囊留出 Gnoix 浮动底栏高度，全屏播放页仍按原布局
patch("App/HongGuoApp.swift",
      "    /// 刚进推荐的时刻：这之后 1.5 秒内才出现的右侧栏（会话晚建好）自己播一遍长出来的动画\n    @Entry var hgRailEnterAt: Date? = nil",
      "    /// 刚进推荐的时刻：这之后 1.5 秒内才出现的右侧栏（会话晚建好）自己播一遍长出来的动画\n    @Entry var hgRailEnterAt: Date? = nil\n    /// 宿主 Gnoix 浮动底栏占用的底部高度（插件容器注入；独立 App / 全屏播放页为 0）\n    @Entry var hgHostBottomInset: CGFloat = 0",
      1)
patch("App/HongGuoApp.swift",
      "            .fullScreenCover(item: $router.player) { HGPlayerScreen(request: $0) }",
      "            .fullScreenCover(item: $router.player) { HGPlayerScreen(request: $0).environment(\\.hgHostBottomInset, 0) }",
      1)
patch("Player/HGNavCapsule.swift",
      "struct HGNavPlaced: ViewModifier {\n    let onLeft: Bool\n    @AppStorage(HGNavPlacement.insetKey) private var extra = 0.0   // 设置一改就重排",
      "struct HGNavPlaced: ViewModifier {\n    let onLeft: Bool\n    @Environment(\\.hgHostBottomInset) private var hostBottomInset\n    @AppStorage(HGNavPlacement.insetKey) private var extra = 0.0   // 设置一改就重排",
      1)
patch("Player/HGNavCapsule.swift",
      "            .padding(.bottom, HGNavPlacement.bottom)",
      "            .padding(.bottom, HGNavPlacement.bottom + hostBottomInset)",
      1)
patch("UI/HGShelfHome.swift",
      "    @AppStorage(HGNavMetrics.leftKey) private var capsuleLeft = false",
      "    @AppStorage(HGNavMetrics.leftKey) private var capsuleLeft = false\n    @Environment(\\.hgHostBottomInset) private var hostBottomInset",
      1)
patch("UI/HGShelfHome.swift",
      "dock(size, width: wide ? infoW : nil).padding(.bottom, max(0, HGNavPlacement.bottom - sb))",
      "dock(size, width: wide ? infoW : nil).padding(.bottom, max(0, HGNavPlacement.bottom + hostBottomInset - sb))",
      1)
patch("UI/HGShelfHome.swift",
      "y: max(0, sb - HGNavPlacement.bottom))",
      "y: max(0, sb - HGNavPlacement.bottom - hostBottomInset))",
      1)

print("guoduo patches applied:", total)
