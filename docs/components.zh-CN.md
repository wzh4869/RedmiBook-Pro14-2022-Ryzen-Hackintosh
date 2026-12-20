# 组件与配置来源

[English](components.en.md) | [返回构建步骤](build.zh-CN.md)

基础 RDNA 2 加速来自 [RembrandtGfx](https://github.com/caoshiyuan0211-blip/winmax2-2022-6800u-hackintosh/tree/a114bdef1d48ecf7a4672d29097af3d91eb3ff80)。本机补充 GPU 属性路径、revision `02 → c7`、Tahoe 入口、命令暂存、M8 视频内存访问、VCN 控制、分配回退与 `vtrim` 回收。完整显卡源码只在 [GPU 仓库](https://github.com/wzh4869/Radeon-680M-Hackintosh) 维护，本仓库固定到候选 32（`VTrimZeroFloor`）提交 `4ac3e05b1436444de3ed554a1f38d2a989087844`。

| 用途 | 版本与来源 |
|---|---|
| 显卡 | [Radeon-680M-Hackintosh `4ac3e05b`: 候选 32 `VTrimZeroFloor`](https://github.com/wzh4869/Radeon-680M-Hackintosh/tree/4ac3e05b1436444de3ed554a1f38d2a989087844) |
| 引导 / 插件基础 | [OpenCore 1.0.8 DEBUG](https://github.com/acidanthera/OpenCorePkg) / [Lilu 1.7.3 (源码快照 0249c3a9)](https://github.com/wzh4869/RedmiBook-Pro14-2022-Ryzen-Hackintosh/releases/tag/deps-snapshot-202612)（[run 50634226787](https://github.com/wzh4869/RedmiBook-Pro14-2022-Ryzen-Hackintosh/actions/runs/50634226787)） |
| AMD 内核 | [AMD Vanilla + local 25G332 match](https://github.com/AMD-OSX/AMD_Vanilla) |
| SMC / 电池 | [VirtualSMC 1.3.8 / SMCBatteryManager](https://github.com/acidanthera/VirtualSMC) |
| 音频 | [AppleALC 1.9.8 + SimpleHDA 1.0.2; CX11880 layout 15](https://github.com/acidanthera/AppleALC) / [upstream](https://github.com/laobamac/SimpleHDA) |
| I2C 输入 | [VoodooI2C 2.9.1 (源码快照 927797d4) / VoodooI2CHID](https://github.com/wzh4869/RedmiBook-Pro14-2022-Ryzen-Hackintosh/releases/tag/deps-snapshot-202612)（[run 50634226787](https://github.com/wzh4869/RedmiBook-Pro14-2022-Ryzen-Hackintosh/actions/runs/50634226787)） |
| PS/2 输入 | [VoodooPS2Controller 2.3.7; keyboard plugin](https://github.com/acidanthera/VoodooPS2) |
| 蓝牙 | [BlueToolFixup 2.7.2](https://github.com/acidanthera/BrcmPatchRAM) / [RealtekBluetoothFirmware 1.0.2 源码提交 22e501a8](https://github.com/yan-ad/bt-realtek/tree/22e501a8a0a7aba8bb4e594bc6f40b1a67391af9)（本地编译）/ [local Ready fix](../bluetooth/README.md)（已合入上游 [RealtekBluetoothCompat PR #3](https://github.com/tanner02/RealtekBluetoothCompat/pull/3) `f510a5cf`） |
| 原生 Wi-Fi | [AirPort_RTW89 0.7.1-BETA 官方 release](https://github.com/FranciumOS-org/AirPort_RTW89/releases/tag/v0.7.1-BETA)（commit `9470f4ea`）：`AirPort_RTW89.kext`（含嵌套 Front）、`BroadTek.kext` 0.3.0、`OwlyAirLinkBridge.kext` 0.1.0 |
| Wi-Fi 历史构建记录 | [AirPort_RTW89 PR #11 提交 54ecd01 + 本地补丁](../wifi/README.md)，仅保留 0.7.0 时代参考，不用于当前 EFI |
| Wi-Fi 兼容依赖 | [OCLP d9604c36: IOSkywalkFamily / IO80211FamilyLegacy / AMFIPass 1.4.1](https://github.com/dortania/OpenCore-Legacy-Patcher/tree/d9604c36a432eaf243ea18659ff4d208187452d7) |
| 存储 / USB 共享 | [NVMeFix 1.1.3 / HoRNDIS rel9.3 (bundle 9.2)](https://github.com/acidanthera/NVMeFix) / [upstream](https://github.com/TomHeaven/HoRNDIS) |
| AMD MCE 匹配 | [AppleMCEReporterDisabler 1.2, codeless XLNC personalities](https://github.com/mikigal/ryzen-hackintosh/tree/5a1fe91a142497b994b0b9af074135207dc4043b) |

版本锁定与下载哈希见 [sources.lock.json](../sources.lock.json)。Lilu 与 VoodooI2C 已改为从本仓库永久 [`deps-snapshot-202612`](https://github.com/wzh4869/RedmiBook-Pro14-2022-Ryzen-Hackintosh/releases/tag/deps-snapshot-202612) Release 下载（按锁定上游提交源码构建，免 GitHub 登录、无 90 天过期风险）；RealtekBluetoothFirmware 的 1.0.2 原上游账号已不可用，锁文件改为从镜像的固定源码提交本地编译。上游 Wi-Fi 0.8.0-BETA、未合并 PR #29 以及 GPU 候选 34 仅做过本地离线评估，未应用到当前基线。

## 配置与正在运行的 EFI 有哪些差异

公开模板来自 25G332 候选 32 的实际配置。只作以下整理：

- 清空序列号、MLB、UUID、ROM，移除机器 VBIOS；装配时填入个人文件。
- 删除 Tahoe 不会选择的 Darwin 24 `RembrandtGfx.kext` 加载项和 15 条 Darwin 24 内核补丁；保留 16 条 Tahoe 有效补丁。当前公开包只装配 Tahoe。
- 省略可选 `RmbMemoryProbe.efi` 日志驱动；原实现和构建入口保留在 [tools/memory-probe](../tools/memory-probe/README.md)。
- 省略本地 `GoodixUSBProbe.kext` USB 描述符探针：它不属于已文档化功能，源码未发布，指纹／Touch ID 也未列为支持功能。
- 与原机一样，只保留 PS/2 键盘插件，移除 IO80211FamilyLegacy 的 Broadcom 插件，并重新签名这两个 bundle。AirPort_RTW89 官方包中的 `BroadTek.kext` 与顶层 `OwlyAirLinkBridge.kext` 在 IOSkywalkFamily 之前加载，`AirPort_RTW89.kext` 与嵌套 Front 在其后加载；Core 内的嵌套 Owly 副本随包保留，不单独加载。

四张 SSDT、触控板的小型 DSDT Find／Replace、16 条 Tahoe 内核补丁、Booter／UEFI 设置和以下启动参数保留原值：

```text
-v keepsyms=1 debug=0x100 msgbuf=4194304 slide=146 agdpmod=pikera -rmbnomode2 -rmbnousb4sleep -rmbnonvcopy -amfipassbeta alcid=15 -rmbvcnprep -rmbcmdstaging -rmballocinspect -rmballoclow -rmballocboth -rmbmmadm -rmbvcn -rmbshared8g -broadtekp2poff
```

`slide=146` 来自这台机器的启动记录，不是所有同型号电脑通用的自动计算结果。`-rmbmmadm -rmbvcn -rmbshared8g` 对应当前 M8 视频内存访问、VCN 启用与共享预算路径；`-rmbcmdstaging -rmballocinspect -rmballoclow -rmballocboth` 是当前候选的暂存与分配回退开关。GPU 注入路径是 root 1；声卡 layout 15 位于 root 0 的音频设备。

模板整理由代码比较和本地离线装配验证，不是一次新的实机启动验收。实机结果见 [验证记录](validation.zh-CN.md)。

## ACPI、VBIOS 与许可

`SSDT-CPUR` 对应本机 16 个处理器 ID；`SSDT-EC-USBX` 与 `SSDT-PNLF` 基于固定 RembrandtGfx 的 ACPI，按本机 EC 路径和 Darwin 条件适配；`SSDT-TPD0` 与配置中的精确 DSDT 补丁用于 ELAN2310。

[vbios](../vbios) 保留固定上游的 `vfct-rom.py` 和 `augment-rom.py`，按 GPL-2.0 发布。它们只生成驱动使用的注入副本（512 MiB／128-bit 表）；本机的 VFCT 与 ROM 不发布。实际 2 GiB 显存来自 P1111 BIOS 的 UMA 菜单，不由 VBIOS 或本仓库脚本修改。[蓝牙](../bluetooth/THIRD_PARTY_NOTICES.md) 与 [Wi-Fi](../wifi/README.md#许可与归属) 各自保留派生代码和依赖归属；AirPort_RTW89 源码及 Linux 固件遵循上游与各自文件许可。

其他组件保持各自许可证。本仓库 GPL-2.0 不改变 Apple、AMD／Realtek 固件或第三方驱动的许可。[早期同型号 EFI](https://github.com/copws/RedmiBookPro2022-Ryzen-Hackintosh-EFI) 是机型研究参考，硬件组合与本机不同。
