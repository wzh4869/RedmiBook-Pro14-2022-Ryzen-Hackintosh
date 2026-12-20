# Component and configuration sources

[中文](components.zh-CN.md) | [Back to build guide](build.en.md)

Basic RDNA 2 acceleration comes from [RembrandtGfx](https://github.com/caoshiyuan0211-blip/winmax2-2022-6800u-hackintosh/tree/a114bdef1d48ecf7a4672d29097af3d91eb3ff80). Local additions cover the GPU property path, revision `02 → c7`, Tahoe entry points, command staging, M8 video-memory access, VCN control, allocation retries and `vtrim` reclamation. Graphics source is maintained in the [GPU repository](https://github.com/wzh4869/Radeon-680M-Hackintosh); this repository pins candidate 32 (`VTrimZeroFloor`) at commit `4ac3e05b1436444de3ed554a1f38d2a989087844`.

| Purpose | Version and source |
|---|---|
| Graphics | [Radeon-680M-Hackintosh `4ac3e05b`: candidate 32 `VTrimZeroFloor`](https://github.com/wzh4869/Radeon-680M-Hackintosh/tree/4ac3e05b1436444de3ed554a1f38d2a989087844) |
| Boot / plugin base | [OpenCore 1.0.8 DEBUG](https://github.com/acidanthera/OpenCorePkg) / [Lilu 1.7.3 (source snapshot 0249c3a9)](https://github.com/wzh4869/RedmiBook-Pro14-2022-Ryzen-Hackintosh/releases/tag/deps-snapshot-202612) ([run 50634226787](https://github.com/wzh4869/RedmiBook-Pro14-2022-Ryzen-Hackintosh/actions/runs/50634226787)) |
| AMD kernel | [AMD Vanilla + local 25G332 match](https://github.com/AMD-OSX/AMD_Vanilla) |
| SMC / battery | [VirtualSMC 1.3.8 / SMCBatteryManager](https://github.com/acidanthera/VirtualSMC) |
| Audio | [AppleALC 1.9.8 + SimpleHDA 1.0.2; CX11880 layout 15](https://github.com/acidanthera/AppleALC) / [upstream](https://github.com/laobamac/SimpleHDA) |
| I2C input | [VoodooI2C 2.9.1 (source snapshot 927797d4) / VoodooI2CHID](https://github.com/wzh4869/RedmiBook-Pro14-2022-Ryzen-Hackintosh/releases/tag/deps-snapshot-202612) ([run 50634226787](https://github.com/wzh4869/RedmiBook-Pro14-2022-Ryzen-Hackintosh/actions/runs/50634226787)) |
| PS/2 input | [VoodooPS2Controller 2.3.7; keyboard plugin](https://github.com/acidanthera/VoodooPS2) |
| Bluetooth | [BlueToolFixup 2.7.2](https://github.com/acidanthera/BrcmPatchRAM) / [RealtekBluetoothFirmware 1.0.2 source commit 22e501a8](https://github.com/yan-ad/bt-realtek/tree/22e501a8a0a7aba8bb4e594bc6f40b1a67391af9) (built locally) / [local Ready fix](../bluetooth/README.en.md) (merged upstream in [RealtekBluetoothCompat PR #3](https://github.com/tanner02/RealtekBluetoothCompat/pull/3) `f510a5cf`) |
| Native Wi-Fi | [AirPort_RTW89 0.7.1-BETA official release](https://github.com/FranciumOS-org/AirPort_RTW89/releases/tag/v0.7.1-BETA) (commit `9470f4ea`): `AirPort_RTW89.kext` (with nested Front), `BroadTek.kext` 0.3.0, `OwlyAirLinkBridge.kext` 0.1.0 |
| Historical Wi-Fi build | [AirPort_RTW89 PR #11 commit 54ecd01 + local patch](../wifi/README.en.md), retained only as a 0.7.0-era reference and not used by the current EFI |
| Wi-Fi compatibility | [OCLP d9604c36: IOSkywalkFamily / IO80211FamilyLegacy / AMFIPass 1.4.1](https://github.com/dortania/OpenCore-Legacy-Patcher/tree/d9604c36a432eaf243ea18659ff4d208187452d7) |
| Storage / USB tethering | [NVMeFix 1.1.3 / HoRNDIS rel9.3 (bundle 9.2)](https://github.com/acidanthera/NVMeFix) / [upstream](https://github.com/TomHeaven/HoRNDIS) |
| AMD MCE matching | [AppleMCEReporterDisabler 1.2, codeless XLNC personalities](https://github.com/mikigal/ryzen-hackintosh/tree/5a1fe91a142497b994b0b9af074135207dc4043b) |

Pinned versions and download hashes are in [sources.lock.json](../sources.lock.json). Lilu and VoodooI2C are now fetched from this repository's permanent [`deps-snapshot-202612`](https://github.com/wzh4869/RedmiBook-Pro14-2022-Ryzen-Hackintosh/releases/tag/deps-snapshot-202612) Release (built from pinned upstream source commits, requiring no GitHub authentication and avoiding 90-day artifact expiry); the original upstream account for RealtekBluetoothFirmware 1.0.2 is unavailable, so the lock file builds it from a pinned mirror source commit. Upstream Wi-Fi 0.8.0-BETA, unmerged PR #29 and GPU candidate 34 were evaluated locally offline only and are not applied to this baseline.

## Differences from the running EFI

The public template derives from the actual candidate 32 configuration for 25G332, with these changes:

- Serial, MLB, UUID and ROM are blank; machine VBIOS is removed. The assembler fills them from personal files.
- The inactive Darwin 24 `RembrandtGfx.kext` entry and 15 Darwin 24 kernel patches are removed; 16 active Tahoe patches remain. The public assembler targets Tahoe only.
- The optional `RmbMemoryProbe.efi` logging driver is omitted. Its source and build entry remain in [tools/memory-probe](../tools/memory-probe/README.en.md).
- The local `GoodixUSBProbe.kext` USB descriptor probe is omitted: it is not part of documented features, its source is not published, and fingerprint / Touch ID is not listed as supported.
- As on the original machine, only the PS/2 keyboard plugin is retained, the Broadcom plugin is removed from IO80211FamilyLegacy, and both bundles are signed again. From the official AirPort_RTW89 package, `BroadTek.kext` and top-level `OwlyAirLinkBridge.kext` load before IOSkywalkFamily; `AirPort_RTW89.kext` and its nested Front load after it. The nested Owly copy inside Core remains in the bundle and is not loaded separately.

The four SSDTs, small trackpad DSDT Find / Replace patch, 16 active Tahoe kernel patches, Booter / UEFI settings and these boot arguments are retained:

```text
-v keepsyms=1 debug=0x100 msgbuf=4194304 slide=146 agdpmod=pikera -rmbnomode2 -rmbnousb4sleep -rmbnonvcopy -amfipassbeta alcid=15 -rmbvcnprep -rmbcmdstaging -rmballocinspect -rmballoclow -rmballocboth -rmbmmadm -rmbvcn -rmbshared8g -broadtekp2poff
```

`slide=146` comes from this machine's boot record; it is not an automatically calculated value for every unit of the same model. `-rmbmmadm -rmbvcn -rmbshared8g` select the current M8 video-memory access, VCN enable and shared-budget path; `-rmbcmdstaging -rmballocinspect -rmballoclow -rmballocboth` are the candidate's staging and allocation fallback switches. GPU properties use root 1; layout 15 is on the root 0 audio device.

The template has been compared and assembled locally; it has not received a new hardware boot acceptance. Hardware results are in the [validation record](validation.en.md).

## ACPI, VBIOS and licenses

`SSDT-CPUR` describes the machine's 16 processor IDs. `SSDT-EC-USBX` and `SSDT-PNLF` derive from the pinned RembrandtGfx ACPI, adapted for the machine's EC path and Darwin conditions. `SSDT-TPD0` and the exact DSDT patch handle ELAN2310.

[vbios](../vbios) retains the upstream `vfct-rom.py` and `augment-rom.py` under GPL-2.0. They generate only the driver's injected copy (512 MiB / 128-bit table); the machine's VFCT and ROM are not published. Actual 2 GiB VRAM comes from the P1111 BIOS UMA menu and is not changed by VBIOS or repository scripts. [Bluetooth](../bluetooth/THIRD_PARTY_NOTICES.md) and [Wi-Fi](../wifi/README.en.md#licenses-and-attribution) retain their derived-source and dependency attribution; AirPort_RTW89 source and Linux firmware follow upstream and per-file licenses.

Other components keep their own licenses. This repository's GPL-2.0 does not change Apple, AMD / Realtek firmware or third-party driver licenses. The [earlier EFI for this model](https://github.com/copws/RedmiBookPro2022-Ryzen-Hackintosh-EFI) was a machine reference with a different hardware combination.
