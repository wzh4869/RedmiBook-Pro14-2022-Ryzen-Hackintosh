# RedmiBook Pro 14 2022 Ryzen Hackintosh

中文 | [English](README.en.md)

RedmiBook Pro 14 2022 锐龙版的 macOS 配置、机型补丁和构建工具。本机运行 **Tahoe 26.7.2 / 25G332**、机型 `MacPro7,1`，使用 GPU 候选 32（`VTrimZeroFloor`）和 P1111 BIOS UMA 菜单的 2 GiB 显存。680M Metal、120 Hz 内屏、原生 Wi-Fi（AirPort_RTW89 0.7.1）、电池、扬声器、触控板、S1 蓝牙鼠标及 4K 硬件解码播放有实机记录；当前目标是 **4K 视频播放**，8K 压力尚未解决。

仓库提供脱敏配置和实际源码构建流程。需要生成自己的 SMBIOS、从本机 VFCT 提取 VBIOS，并构建显卡与本地蓝牙兼容插件；没有可直接复制安装的预编译 EFI。第一次使用请按 [构建与试用步骤](docs/build.zh-CN.md) 操作。

## 本机硬件

| 项目 | 配置 |
|---|---|
| CPU / 内存 | Ryzen 7 6800H，8 核 16 线程；16 GB LPDDR5 |
| GPU | Radeon 680M，`1002:1681` revision `02`；P1111 BIOS UMA 菜单设为 2 GiB（注入的 VBIOS 表保持 512 MiB / 128-bit，实际显存由 UMA 提供） |
| 内屏 | BOE NE140QDM-NX2，2560 × 1600、120 Hz |
| Wi-Fi / 蓝牙 | RTL8852BE `10ec:b852` / USB `0cb8:c559` |
| 声卡 | Conexant CX11880 `14f1:1f86`，layout 15 |
| 触控板 | ELAN2310 I2C HID `04f3:3238` |
| SSD / BIOS | KIOXIA BG5 512 GB / RMARB4B0P1111（P1111，UMA 2G） |

同名机型可能更换网卡、声卡或面板。先核对硬件；其他组合没有测试。

## 当前能用到什么程度

截至 2026-12-17，当前系统使用 `MacPro7,1` 和 GPU 候选 32。macOS 15 的结果属于历史记录，原系统卷已删除。来源见 [Radeon 680M 仓库](https://github.com/wzh4869/Radeon-680M-Hackintosh)。

| 功能 | 实测范围 |
|---|---|
| 启动 / 存储 | Tahoe 进入桌面，APFS 写入与读回通过；本机仍用外置 U 盘 EFI 引导 |
| GPU / 内屏 | 候选 32 启动核验、Metal 功能与合成负载、240 轮显存 churn 探针通过；2560 × 1600、1280 × 800 HiDPI、120 Hz |
| Wi-Fi / 电池 | AirPort_RTW89 0.7.1 系统界面连接、HTTPS 联网、`en0` 正常；电量和交流电状态正常 |
| 音频 / 输入 | 11 月 9 日实测扬声器、Safari B 站至少 30 秒、触控板移动点击和双／三指手势；键盘可用 |
| 蓝牙 | 11 月 9 日实测 S1 鼠标配对、加密、移动、按键、滚轮及关闭再开启后的短期重连；候选 32 未重复全部外设测试 |
| 视频 / 硬解 | 当前启用 `-rmbmmadm -rmbvcn -rmbshared8g`；4K 硬件解码播放正常，系统 AV1 插件独立安装；播放期间只读检查无新 panic／诊断，最近 60 秒大分配 0 失败 |

**8K 压力尚未解决。** Edge 播放 YouTube 8K 时仍可见 VTDecoder 49.8 MB 输出缓冲分配失败／无望重试；本地可选的 64 KiB 碎片重试（候选 34）、AirPort_RTW89 官方 0.8.0-BETA、未合并 PR #29 唤醒实验和 AV1 引用回收包均只在本地离线准备，**未应用到当前基线**，也不是 4K 目标必需项。睡眠／唤醒（尤其电池供电）、外接显示、麦克风录音、摄像头、指纹、长时或 4K 编码、DRM 和长期稳定性没有验收。详细日期与测试边界见 [验证记录](docs/validation.zh-CN.md)。

## 从哪里开始

- [构建与试用步骤](docs/build.zh-CN.md)：准备依赖、个人配置、生成 EFI、从备用 U 盘试用和回退。
- [efi/config.template.plist](efi/config.template.plist)、[acpi](acpi)：本机配置模板和四张 SSDT 的源码。
- [蓝牙补丁](bluetooth/README.md)：RTL8852B 的 25G332 就绪阶段修复。
- [Wi-Fi 说明](wifi/README.md)：当前使用官方 AirPort_RTW89 0.7.1-BETA；目录另保留历史 PR #11 源码构建记录。
- [Radeon 680M 仓库](https://github.com/wzh4869/Radeon-680M-Hackintosh)：显卡源码、实验与 Metal 工具，固定提交 `4ac3e05b`。
- [组件来源](docs/components.zh-CN.md)：版本、上游归属和配置差异。

## 许可证

本仓库原创代码与文档采用 [GPL-2.0](LICENSE)。派生代码保留原作者声明，第三方组件按各自许可证使用。Git 源码树不包含预编译 kext、构建产物、Apple 系统文件、固件、个人身份或原始机器日志；按锁定上游提交通过 GitHub Actions 源码构建的开源 `Lilu` 与 `VoodooI2C` 快照连同许可证及构建记录归档在 [`deps-snapshot-202612`](https://github.com/wzh4869/RedmiBook-Pro14-2022-Ryzen-Hackintosh/releases/tag/deps-snapshot-202612) Release 资产中。
