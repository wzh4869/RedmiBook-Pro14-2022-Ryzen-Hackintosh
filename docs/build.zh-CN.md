# 构建与试用

[English](build.en.md) | [返回首页](../README.md)

这套流程重建本机的 Tahoe 25G332 配置，输出本地 `build/EFI/`。它不制作 macOS 安装器，也不写入磁盘 EFI 分区。需要自己的 25G332 系统文件、同机 VFCT 和兼容组件；第一次装系统时，先准备能启动的基础 EFI，不能用别人的序列号或 VBIOS 代替这些输入。

## 1. 准备工具和仓库

构建机可以是 Intel 或 Apple Silicon Mac。需要 Python 3.10 或更新版本、Git、Xcode Command Line Tools（含 `make` 与 macOS SDK）和 `iasl`。`iasl` 可从 [ACPICA](https://github.com/acpica/acpica/releases) 取得，或使用 Homebrew 的 `acpica` 包。

```sh
git clone https://github.com/wzh4869/RedmiBook-Pro14-2022-Ryzen-Hackintosh.git
git clone https://github.com/wzh4869/Radeon-680M-Hackintosh.git
cd RedmiBook-Pro14-2022-Ryzen-Hackintosh
git -C ../Radeon-680M-Hackintosh checkout --detach 4ac3e05b1436444de3ed554a1f38d2a989087844
python3 --version
xcrun --find clang
make --version
iasl -v
```

两个仓库放在同一父目录。GPU 使用的固定提交见 [sources.lock.json](../sources.lock.json) 的 `gpu.commit`；在 GPU 仓库切到该提交后再构建。

## 2. 下载通用依赖

```sh
python3 scripts/fetch_inputs.py
```

脚本下载 OpenCore 1.0.8 DEBUG、VirtualSMC、输入、音频、AirPort_RTW89 0.7.1-BETA 等固定包，校验 SHA-256，整理到 `build/inputs/`。完整版本、提交与链接在 [组件来源](components.zh-CN.md) 和 [锁定文件](../sources.lock.json)。

其中有三项需要特别说明：

- **Lilu 1.7.3 与 VoodooI2C 2.9.1** 来自本仓库永久归档的 [`deps-snapshot-202612`](https://github.com/wzh4869/RedmiBook-Pro14-2022-Ryzen-Hackintosh/releases/tag/deps-snapshot-202612) GitHub Release（由 `.github/workflows/build-deps-snapshot.yml` 按锁定上游提交 `0249c3a9` 与 `927797d4` 源码构建，含上游许可证与 `PROVENANCE.json`）。下载**无需登录 GitHub**，不会像上游 Actions 产物一样在 90 天后过期；Git 源码树本身仍不包含任何预编译 kext。重新构建的二进制不声明与旧上游 CI 产物逐字节一致。
- **AirPort_RTW89 0.7.1-BETA** 使用官方 release ZIP，包含顶层 `AirPort_RTW89.kext`（内部嵌套 `AirPortRTW89Front.kext`）、顶层 `BroadTek.kext`，以及仅嵌套在 Core 内的 `OwlyAirLinkBridge.kext`。脚本按上游安装方式把 Owly 复制到顶层 `build/inputs/OwlyAirLinkBridge.kext`。
- **RealtekBluetoothFirmware 1.0.2** 的原上游账号已不可用；脚本下载镜像仓库 `yan-ad/bt-realtek` 中固定提交 `22e501a8` 的源码归档（已核对与 1.0.2 缓存源码的 44 个文件逐字节一致），在本地运行 `make` 编译出 `build/inputs/RealtekBluetoothFirmware.kext`。重新编译的二进制不承诺与旧 release 逐字节相同。

Wi-Fi 还需要下面三个兼容包。打开链接，将 ZIP 保存在 `build/downloads/`，保留文件名：

| 包 | 下载 |
|---|---|
| IOSkywalkFamily | [IOSkywalkFamily-v1.2.0.zip](https://raw.githubusercontent.com/dortania/OpenCore-Legacy-Patcher/d9604c36a432eaf243ea18659ff4d208187452d7/payloads/Kexts/Wifi/IOSkywalkFamily-v1.2.0.zip) |
| IO80211FamilyLegacy | [IO80211FamilyLegacy-v1.0.0.zip](https://raw.githubusercontent.com/dortania/OpenCore-Legacy-Patcher/d9604c36a432eaf243ea18659ff4d208187452d7/payloads/Kexts/Wifi/IO80211FamilyLegacy-v1.0.0.zip) |
| AMFIPass | [AMFIPass-v1.4.1-RELEASE.zip](https://raw.githubusercontent.com/dortania/OpenCore-Legacy-Patcher/d9604c36a432eaf243ea18659ff4d208187452d7/payloads/Kexts/Acidanthera/AMFIPass-v1.4.1-RELEASE.zip) |

这些文件由你自行取得并留在本机。下载后执行：

```sh
python3 scripts/prepare_compat.py
```

脚本核对固定归档哈希并复制需要的 kext，不修改系统。不要用新版同名包替换。

## 3. 准备个人身份和 VBIOS

生成一次身份，以后重建复用同一文件：

```sh
python3 scripts/prepare_identity.py \
  --macserial build/inputs/OpenCorePkg/Utilities/macserial/macserial
```

输出 `private/smbios.plist`，权限为 0600。它填写 MacPro7,1 的序列号、MLB、UUID 和 ROM。已有个人身份时，可把相同字段的 plist 放在这个路径；不要上传它。

VBIOS 必须来自自己的这台红米本。在 Linux Live 系统中复制 ACPI 表：

```sh
sudo cp /sys/firmware/acpi/tables/VFCT ./VFCT
sudo chown "$(id -u):$(id -g)" ./VFCT
```

把这个文件传到构建仓库的 `private/VFCT`，然后执行：

```sh
python3 scripts/prepare_vbios.py --vfct private/VFCT
```

输出 `private/680m.rom`。脚本保留原提取方法，生成给驱动注入的 PCI 73ff 副本及 512 MiB／128 bit 表，检查校验和；本机候选 32 使用的也是这个 512 MiB／128 bit 注入表。实际可用的 2 GiB 显存来自 P1111 BIOS 的 UMA 菜单，脚本不刷写 BIOS，也不修改 UMA 或固件预留。若没有设置 UMA 2G，不要把这张表当作显存扩容。本流程验证的是 P1111 UMA 2G + 512 MiB／128 bit 注入表这一组合。

## 4. 构建显卡

按 [GPU 构建说明](https://github.com/wzh4869/Radeon-680M-Hackintosh/blob/4ac3e05b1436444de3ed554a1f38d2a989087844/docs/build.zh-CN.md) 从自己的 25G332 系统提取 Metal 输入，准备匹配的 yellow_carp 固件并构建。该提交发布候选 32（`VTrimZeroFloor`）源码，完成后应有：

```text
../Radeon-680M-Hackintosh/build/RembrandtGfx/RembrandtGfx.kext
```

构建可以在另一台 Mac 上完成；系统输入必须来自目标版本。驱动只针对记录的 25G332 字节匹配，不承诺更新 macOS 后仍可使用。

## 5. 构建蓝牙

按 [蓝牙说明](../bluetooth/README.md) 取得固定 SDK／Lilu 和自己 25G332 的 `bluetoothd`，运行构建。输出：

```text
bluetooth/build/RealtekBluetoothCompat.kext
```

Wi-Fi 无需再本地编译：`fetch_inputs.py` 已把官方 0.7.1-BETA 的 `AirPort_RTW89.kext`、`BroadTek.kext` 和顶层 `OwlyAirLinkBridge.kext` 放到 `build/inputs/`，其中包含嵌套的 `AirPortRTW89Front.kext`。`wifi/` 目录中的 `build.py` 和补丁属于 0.7.0 时代的 PR #11 历史构建记录，**不要**再用它覆盖 `build/inputs/AirPort_RTW89.kext`。

## 6. 装配和校验 EFI

以下命令在红米仓库根目录运行：

```sh
python3 scripts/assemble_efi.py \
  --inputs build/inputs \
  --gpu-kext ../Radeon-680M-Hackintosh/build/RembrandtGfx/RembrandtGfx.kext \
  --bluetooth-kext bluetooth/build/RealtekBluetoothCompat.kext \
  --identity private/smbios.plist \
  --vbios private/680m.rom \
  --iasl "$(command -v iasl)"
```

成功后得到 `build/EFI/` 和 `build/EFI-manifest.json`。脚本编译四张 SSDT，补入个人配置与 VBIOS，检查启用的文件、x86_64 架构、依赖顺序，并运行 OpenCore 1.0.8 的 `ocvalidate`。不会挂载或写入 ESP。

输出目录已经存在时会停止；再次构建可加 `--output build/EFI-next`，保留前一份结果。若缺少输入，按报错文件名补齐后重试。

配置源是 [config.template.plist](../efi/config.template.plist)，来自候选 32 的实际配置。它保留 26 个启用的内核加载项、16 条 Tahoe 有效补丁、四张 SSDT 和当前启动参数；清空个人身份并移除机器 VBIOS；移除不参与 Tahoe 启动的 Darwin 24 GPU 项和 15 条 Darwin 24 补丁；省略可选 UMA 日志驱动 `RmbMemoryProbe.efi` 和本地 `GoodixUSBProbe.kext` USB 描述符探针（后者源码未发布，不属于已文档化功能）。具体差异与完整启动参数见 [组件与配置说明](components.zh-CN.md)。

## 7. 从备用 U 盘试用

先保留完整的可启动 EFI 和对应的 U 盘引导入口。将生成的 `EFI` 文件夹放到另一只备用 U 盘的 FAT32 EFI 分区，不覆盖唯一的工作 EFI。这里只提供构建结果，磁盘选择由你核对型号和容量后手动完成。

从固件启动菜单选择备用 U 盘。进入桌面后，先检查内屏、键盘、触控板和 Wi-Fi，再运行 [GPU 测试工具](https://github.com/wzh4869/Radeon-680M-Hackintosh/blob/4ac3e05b1436444de3ed554a1f38d2a989087844/tools/README.md)。GPU 通过应输出 `passed: true`，蓝牙再用自己的外设进行配对和输入测试。

无法进入桌面或出现新问题时，从固件菜单选择原来可工作的 U 盘。需要恢复时，将完整的原 EFI 放回测试盘；不要只替换一个 kext，留下与它不匹配的配置。本次公开仓库同步没有在红米实机重新启动；实机当前仍运行候选 32。构建通过与历史实机通过是两项不同结果。

当前目标是 4K 视频播放：候选 32 已启用 `-rmbmmadm -rmbvcn -rmbshared8g`，4K 硬件解码播放正常，系统 AV1 插件为独立安装，不在本仓库内。8K 压力、睡眠／唤醒、外接显示、长时或 4K 编码和 DRM 没有通过验收。
