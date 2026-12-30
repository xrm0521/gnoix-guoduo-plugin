# 果多 Gnoix 插件

把开源 iOS 短剧 App [GuoDuo / 果多](https://github.com/81199000/GuoDuo)（GPL-3.0）改成 Gnoix 插件。CI 克隆上游源码，`scripts/patch_guoduo.py` 做最小补丁（去掉 `@main`、资源改从插件 framework bundle 加载、版本号改读插件 Info.plist、C 核心改 module map 导入），再把源码与 `liblvguo_core.a` 编进 `GuoDuoPlugin.framework`。

产物 `guoduo.gnoixplugin` 是 zip（根目录 `manifest.json` + `GuoDuoPlugin.framework/`），不要解压。需要 iOS 18.4+。

## 已知差异

- 数据存在 Gnoix 沙盒里，与独立版果多不互通。
- 相机 / 相册 / 本地网络权限依赖 Gnoix 宿主自身的 Info.plist；后台音频依赖宿主开启对应能力。
- 果多的 AppDelegate / 快捷菜单 / SceneDelegate 不走，插件入口为 `GuoDuoPluginEntry.register()`。
- 果多本体经常更新；上游改动导致补丁不匹配时 CI 会直接失败，需要更新 `scripts/patch_guoduo.py`。

## 许可

果多以 GNU GPL-3.0 发布，本插件同为 GPL-3.0。
