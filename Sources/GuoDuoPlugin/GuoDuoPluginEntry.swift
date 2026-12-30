// 果多 Gnoix 插件入口
// 果多本体源码来自开源项目 81199000/GuoDuo（GPL-3.0），CI 构建时克隆并打补丁后编入本 framework。
import CoreText
import Foundation
import SwiftUI
import GnoixPluginKit

extension Bundle {
    /// 插件 framework 的 bundle：果多的 Assets.car、hgcore.js、字体都随 framework 打包。
    static var guoduoPlugin: Bundle { Bundle(for: GuoDuoPluginEntry.self) }
}

@objc(GuoDuoPluginEntry)
@MainActor
public final class GuoDuoPluginEntry: NSObject, GnoixPluginEntryPoint {
    public static func register() {
        registerBundledFont()
        ModuleRegistry.shared.register(
            RegisteredModule(
                descriptor: GuoDuoModule.descriptor,
                capabilities: GuoDuoModule.capabilities,
                makeModule: { GuoDuoModule() }
            )
        )
    }

    /// 原 App 靠 Info.plist 的 UIAppFonts 注册马善政体；插件里手动注册 framework 内的字体。
    private static func registerBundledFont() {
        guard let url = Bundle.guoduoPlugin.url(forResource: "MaShanZheng-Regular", withExtension: "ttf") else { return }
        CTFontManagerRegisterFontsForURL(url as CFURL, .process, nil)
    }
}

@MainActor
public final class GuoDuoModule: GnoixModule {
    public static var descriptor = GnoixModuleDescriptor(
        id: "guoduo",
        title: "果多",
        iconSystemName: "play.square.stack.fill",
        order: 160,
        version: "1.0.0"
    )
    public static var capabilities: Set<GnoixCapability> = [.backgroundAudio, .localNetwork, .largeCache]

    public init() {}

    public func makeRootView(context: GnoixModuleContext) -> AnyView {
        AnyView(GuoDuoRootContainer())
    }

    public func makeSettingsView(context: GnoixModuleContext) -> AnyView? {
        AnyView(GuoDuoRootContainer())
    }
}

/// 复刻 HongGuoApp 的 WindowGroup 装配与启动初始化。
struct GuoDuoRootContainer: View {
    @AppStorage(HGAppearance.key) private var appearance = HGAppearance.dark.rawValue

    init() {
        Self.bootstrapOnce()
    }

    private static let bootstrap: Void = {
        if !UserDefaults.standard.bool(forKey: "hg.home.style.migrated.v2") {
            UserDefaults.standard.set(HGHomeStyle.shelf.rawValue, forKey: HGHomeStyle.key)
            UserDefaults.standard.set(true, forKey: "hg.home.style.migrated.v2")
        }
        DTVApp.migrate()
        _ = HGCore.shared
        HGCore.startHotUpdate()
        DYStorageFiles.cleanLeftoversAtLaunch()
        _ = HGOffline.shared
        URLCache.shared = URLCache(memoryCapacity: 32 << 20, diskCapacity: 200 << 20)
        HGImageCache.shared.trimIfNeeded()
        Task { await HGMediaCache.shared.enforceLimit() }
    }()

    private static func bootstrapOnce() {
        _ = bootstrap
    }

    private var colorScheme: ColorScheme? {
        switch HGAppearance(rawValue: appearance) ?? .dark {
        case .system: nil
        case .light: .light
        case .dark: .dark
        }
    }

    var body: some View {
        HGRootView()
            .tint(HGTheme.accent)
            .preferredColorScheme(colorScheme)
            // Gnoix 浮动底栏约占底部 82pt；根页面底栏/胶囊整体上移 51pt（34 → 85），留约 3pt 缝。
            .environment(\.hgHostBottomInset, 51)
    }
}
