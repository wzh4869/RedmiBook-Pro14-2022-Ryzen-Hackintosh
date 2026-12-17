# RTL8852BE 原生 Wi-Fi

[English](README.en.md)

本项目当前 EFI 使用官方 [AirPort_RTW89 0.7.1-BETA](https://github.com/FranciumOS-org/AirPort_RTW89/releases/tag/v0.7.1-BETA) release（commit `9470f4ea`），面向本机 RTL8852BE 网卡（PCI `10ec:b852`）。连接网络使用 macOS 系统 Wi-Fi 菜单和设置，`rtw89ctl` 用于诊断。

`python3 scripts/fetch_inputs.py` 会下载并校验官方 release ZIP（`AirPort_RTW89-0.7.1.zip`），把顶层 `AirPort_RTW89.kext`（含嵌套 `AirPortRTW89Front.kext`）、顶层 `BroadTek.kext` 0.3.0 和复制到顶层的 `OwlyAirLinkBridge.kext` 0.1.0 放入 `build/inputs/`。包内的 Owly 原本只嵌套在 Core 中，脚本按上游安装方式另复制一份到顶层供单独加载；Core 内的嵌套副本随包保留，不再单独加载。加载顺序和兼容组件见 [构建说明](../docs/build.zh-CN.md)。

已在红米实机 macOS Tahoe、构建 `25G332` 上确认系统菜单连接和 HTTPS 访问。保存网络、自动重连和睡眠唤醒没有专项验证；其他 Realtek 型号没有实机验证。公开构建检查不等于重新完成这些实机测试。

## 当前 release 包含的组件

| 文件 | 说明 |
|---|---|
| `AirPort_RTW89.kext` | 主驱动，内部含 `Contents/PlugIns/AirPortRTW89Front.kext`；两者都需要加载项 |
| `BroadTek.kext` 0.3.0 | 顶层加载，位于 IOSkywalkFamily 之前 |
| `OwlyAirLinkBridge.kext` 0.1.0 | 顶层加载，位于 IOSkywalkFamily 之前；由 `fetch_inputs.py` 从 Core 内嵌套副本复制 |
| `IOSkywalkFamily` / `IO80211FamilyLegacy` / `AMFIPass` | 独立取得的 OCLP d9604c36 兼容包，由 `prepare_compat.py` 核对并复制 |

## 历史 PR #11 源码与补丁（仅供参考）

本目录保留 0.7.0 时代的公开源码构建记录：源码来自 [FranciumOS-org/AirPort_RTW89 PR #11](https://github.com/FranciumOS-org/AirPort_RTW89/pull/11) 的提交 `54ecd01ee1e3e5c0b378611a989b8d8c11e58579`（归档仓库 [hrx114514x/AirPort_RTW89](https://github.com/hrx114514x/AirPort_RTW89)）。

[`patches/0001-native-build.patch`](patches/0001-native-build.patch) 保留已使用的两文件构建修正：

- `Makefile`：用户态测试和诊断工具统一构建为 x86_64；源码归档没有 `.git` 时由参数写入来源提交；Core 与嵌套 Front 组装后重新签名并严格验证。
- `tools/check_kpi.py`：通过本地 KDK 离线核对 x86_64 直接导入符号，方便在 Apple Silicon 主机上构建 Intel 驱动。

没有修改 Linux 网卡源码，没有更改上游 bundle 版本。历史归档包含固定的 Linux、MacKernelSDK、hostap 和 Mbed TLS 内容；全部来源、归档校验值和固件提交见 [`source-lock.json`](source-lock.json)。

### 历史构建入口

在 macOS 上需要 Xcode 命令行工具、macOS SDK、Python 3.9 或更新版本；Apple Silicon 主机还需要能够运行 x86_64 用户态程序。Apple 组件由构建者自行取得并保存在本机，本仓库不包含 Apple kext、KDK 或固件二进制。

1. 从 [Apple Developer 下载页面](https://developer.apple.com/download/all/?q=Kernel%20Debug%20Kit) 取得 KDK。已有构建的离线检查使用 KDK `15.8.1 / 24H32`。`--kdk` 指向其 `System/Library`，其中需要 `Kernels/kernel`、`Extensions/IOPCIFamily.kext` 和 `Extensions/IONetworkingFamily.kext`。换用其他目标系统的 KDK 时，检查结果对应所提供的 KDK；旧 KDK 的符号检查不证明 Tahoe 的 ABI 兼容。
2. 在仓库根目录准备 `build/inputs/` 中的上述 OCLP 兼容包，然后执行（替换 KDK 路径）：

```sh
python3 wifi/build.py \
  --kdk "/path/to/KDK_15.8.1_24H32.kdk/System/Library" \
  --compat-kexts build/inputs \
  --jobs 4
```

脚本下载并核对固定源码归档，重新解压源码，应用局部补丁，然后调用上游 `make fetch-firmware` 和 `make bundle`。固件使用源码中固定的 linux-firmware 提交及 `firmware/SHA256SUMS` 校验；下载内容仅保存在忽略提交的 `wifi/build/` 中。成功后得到 `wifi/build/AirPort_RTW89.kext`（含 Front）、`wifi/build/rtw89ctl`、`wifi/build/build-manifest.json` 及日志；`make bundle` 包含上游用户态测试，脚本另外核对 Front 的 KDK 直接导入符号和最终 bundle 的严格签名。KDK 检查允许上游旧网络虚表预留槽，不验证实际内核链接、完整 ABI、网络连接或睡眠唤醒。

2026-11-11 从公开归档执行本目录的独立构建入口通过：28 个上游用户态场景、原生扫描请求样例、Core/Front 的 x86_64 架构与 KDK 直接导入检查、最终严格签名均通过。Core 与 Front 可执行文件的 SHA-256 和已有实测构建一致。

**不要用历史 `wifi/build.py` 的产物覆盖当前 `build/inputs/AirPort_RTW89.kext`。** 当前 EFI 只使用官方 0.7.1-BETA release；本目录脚本、补丁和 `source-lock.json` 仅作为 0.7.0 历史构建记录保留。

## 许可与归属

AirPort_RTW89 的代码和本地派生补丁遵循上游 GPL-2.0。Linux 驱动及头文件按各文件的 SPDX 声明许可；hostap 使用 BSD-3-Clause，Mbed TLS 使用 Apache-2.0 或 GPL-2.0-or-later，MacKernelSDK 保留其原始许可。许可副本在 [`licenses/`](licenses/)，完整第三方源码和各文件声明保留在固定源码归档中；官方 release 的二进制随包保留其上游许可与声明。

上游作者及 Linux、Realtek、AirPort_RTW88、Realtek-AirPort-Family、OpenIntelWireless、OCLP、Acidanthera、hostap 和 Mbed TLS 的贡献归属见解压源码的 `CREDITS.md`。本目录只整理历史构建修正。
