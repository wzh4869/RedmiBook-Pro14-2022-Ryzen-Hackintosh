# Build and trial guide

[中文](build.zh-CN.md) | [Back to README](../README.en.md)

This workflow rebuilds the machine's Tahoe 25G332 configuration into local `build/EFI/`. It does not create a macOS installer or write an EFI partition. You need your own 25G332 system files, this machine's VFCT and compatibility components. For an initial installation, prepare a bootable basic EFI first; another machine's serial numbers or VBIOS cannot replace these inputs.

## 1. Tools and repositories

Use an Intel or Apple Silicon Mac with Python 3.10 or newer, Git, Xcode Command Line Tools (including `make` and the macOS SDK) and `iasl`. Obtain `iasl` from [ACPICA](https://github.com/acpica/acpica/releases) or the Homebrew `acpica` package.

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

Keep the repositories under the same parent directory. The pinned graphics commit is `gpu.commit` in [sources.lock.json](../sources.lock.json); check out that commit in the GPU repository before building.

## 2. Download common dependencies

```sh
python3 scripts/fetch_inputs.py
```

The script downloads pinned OpenCore 1.0.8 DEBUG, VirtualSMC, input, audio, AirPort_RTW89 0.7.1-BETA and other packages, verifies SHA-256 and arranges them under `build/inputs/`. Versions, commits and links are listed in [component sources](components.en.md) and the [lock file](../sources.lock.json).

Three items need special notes:

- **Lilu 1.7.3 and VoodooI2C 2.9.1** are downloaded from this repository's permanent [`deps-snapshot-202612`](https://github.com/wzh4869/RedmiBook-Pro14-2022-Ryzen-Hackintosh/releases/tag/deps-snapshot-202612) GitHub Release, built from pinned upstream source commits (`0249c3a9` and `927797d4`) by `.github/workflows/build-deps-snapshot.yml` with upstream licenses and `PROVENANCE.json`. Downloads require **no GitHub authentication** and do not expire after 90 days like upstream Actions artifacts. The Git source tree itself still contains no prebuilt kexts; rebuilt binaries are not claimed byte-identical to earlier upstream CI artifacts.
- **AirPort_RTW89 0.7.1-BETA** uses the official release ZIP: top-level `AirPort_RTW89.kext` (with nested `AirPortRTW89Front.kext`), top-level `BroadTek.kext`, and `OwlyAirLinkBridge.kext` nested only inside Core. The script copies Owly to top-level `build/inputs/OwlyAirLinkBridge.kext`, following the upstream installer.
- **RealtekBluetoothFirmware 1.0.2** is no longer available from its original upstream account. The script downloads the source archive of pinned commit `22e501a8` from the mirror `yan-ad/bt-realtek` (verified byte-identical across all 44 files with the cached 1.0.2 source) and runs `make` locally to produce `build/inputs/RealtekBluetoothFirmware.kext`. The rebuilt binary is not claimed to be byte-identical to the old release.

Wi-Fi also needs these three compatibility archives. Open the links and save the ZIPs in `build/downloads/`, retaining their filenames:

| Package | Download |
|---|---|
| IOSkywalkFamily | [IOSkywalkFamily-v1.2.0.zip](https://raw.githubusercontent.com/dortania/OpenCore-Legacy-Patcher/d9604c36a432eaf243ea18659ff4d208187452d7/payloads/Kexts/Wifi/IOSkywalkFamily-v1.2.0.zip) |
| IO80211FamilyLegacy | [IO80211FamilyLegacy-v1.0.0.zip](https://raw.githubusercontent.com/dortania/OpenCore-Legacy-Patcher/d9604c36a432eaf243ea18659ff4d208187452d7/payloads/Kexts/Wifi/IO80211FamilyLegacy-v1.0.0.zip) |
| AMFIPass | [AMFIPass-v1.4.1-RELEASE.zip](https://raw.githubusercontent.com/dortania/OpenCore-Legacy-Patcher/d9604c36a432eaf243ea18659ff4d208187452d7/payloads/Kexts/Acidanthera/AMFIPass-v1.4.1-RELEASE.zip) |

Obtain these files yourself and keep them locally. Then run:

```sh
python3 scripts/prepare_compat.py
```

The script checks the pinned archive hashes and copies the required kexts without changing the system. Do not substitute newer packages with the same names.

## 3. Personal identity and VBIOS

Generate an identity once, then reuse the file for later builds:

```sh
python3 scripts/prepare_identity.py \
  --macserial build/inputs/OpenCorePkg/Utilities/macserial/macserial
```

The output is `private/smbios.plist` with permissions 0600. It supplies MacPro7,1 serial, MLB, UUID and ROM fields. If you already have a personal identity, put a plist with those fields at this path. Do not upload it.

The VBIOS must come from your own RedmiBook. Copy the ACPI table in a Linux Live system:

```sh
sudo cp /sys/firmware/acpi/tables/VFCT ./VFCT
sudo chown "$(id -u):$(id -g)" ./VFCT
```

Transfer that file to `private/VFCT` in the build repository, then run:

```sh
python3 scripts/prepare_vbios.py --vfct private/VFCT
```

The output is `private/680m.rom`. The script retains the upstream extraction method, creates the injected PCI 73ff copy and 512 MiB / 128-bit table, and checks the checksum. Candidate 32 on this machine also uses this 512 MiB / 128-bit injected table. The actual 2 GiB VRAM comes from the P1111 BIOS UMA menu; the script does not flash the BIOS or change UMA or firmware reservations. Without UMA 2G, do not treat this table as VRAM expansion. This workflow validates the combination of P1111 UMA 2G plus the 512 MiB / 128-bit injected table.

## 4. Build graphics

Follow the [GPU build guide](https://github.com/wzh4869/Radeon-680M-Hackintosh/blob/4ac3e05b1436444de3ed554a1f38d2a989087844/docs/build.en.md): extract Metal input from your own 25G332 system, supply matching yellow_carp firmware and build. That commit publishes candidate 32 (`VTrimZeroFloor`) source. The result should be:

```text
../Radeon-680M-Hackintosh/build/RembrandtGfx/RembrandtGfx.kext
```

You may build on another Mac, but the system inputs must come from the target version. The driver matches the recorded 25G332 bytes; compatibility after a macOS update is not established.

## 5. Build Bluetooth

Use the [Bluetooth guide](../bluetooth/README.en.md) to obtain pinned SDK / Lilu dependencies and your own 25G332 `bluetoothd`, then build. Its output is:

```text
bluetooth/build/RealtekBluetoothCompat.kext
```

Wi-Fi needs no further local build: `fetch_inputs.py` already places the official 0.7.1-BETA `AirPort_RTW89.kext`, `BroadTek.kext` and top-level `OwlyAirLinkBridge.kext` in `build/inputs/`, including nested `AirPortRTW89Front.kext`. The `build.py` and patch in `wifi/` are historical PR #11 build records from the 0.7.0 era; **do not** use them to overwrite `build/inputs/AirPort_RTW89.kext`.

## 6. Assemble and validate EFI

Run from the RedmiBook repository root:

```sh
python3 scripts/assemble_efi.py \
  --inputs build/inputs \
  --gpu-kext ../Radeon-680M-Hackintosh/build/RembrandtGfx/RembrandtGfx.kext \
  --bluetooth-kext bluetooth/build/RealtekBluetoothCompat.kext \
  --identity private/smbios.plist \
  --vbios private/680m.rom \
  --iasl "$(command -v iasl)"
```

Successful output is `build/EFI/` and `build/EFI-manifest.json`. The script compiles four SSDTs, adds your identity and VBIOS, checks enabled files, x86_64 architecture and dependency order, and runs OpenCore 1.0.8 `ocvalidate`. It does not mount or write an ESP.

An existing output directory is refused. Add `--output build/EFI-next` for another build while retaining the previous result. Missing inputs are reported by filename.

The configuration source is [config.template.plist](../efi/config.template.plist), derived from the actual candidate 32 configuration. It keeps 26 enabled kernel load entries, 16 active Tahoe patches, four SSDTs and the current boot arguments; blanks personal identity and removes machine VBIOS; removes the inactive Darwin 24 GPU entry and 15 Darwin 24 patches; and omits the optional UMA logging driver `RmbMemoryProbe.efi` and the local `GoodixUSBProbe.kext` USB descriptor probe (source not published and not part of documented features). See [component and configuration notes](components.en.md) for exact differences and all boot arguments.

## 7. Trial from a spare USB

Keep a complete working EFI and its bootable USB entry. Copy the generated `EFI` folder to the FAT32 EFI partition of another spare USB, preserving your only working EFI. Disk selection remains a manual step: check the device model and capacity before copying.

Choose the spare USB in the firmware boot menu. After reaching the desktop, check the display, keyboard, trackpad and Wi-Fi, then run the [GPU tools](https://github.com/wzh4869/Radeon-680M-Hackintosh/blob/4ac3e05b1436444de3ed554a1f38d2a989087844/tools/README.en.md). GPU success should print `passed: true`. Test Bluetooth pairing and input with your own peripheral.

If boot fails or new problems appear, choose the original working USB in the firmware menu. Restore the complete original EFI to the test device when needed; replacing only one kext can leave mismatched configuration. This public repository sync did not boot the RedmiBook again; the machine still runs candidate 32. Build validation and historical hardware validation are separate results.

The current target is 4K video playback: candidate 32 enables `-rmbmmadm -rmbvcn -rmbshared8g`, 4K hardware-decoded playback works, and the system AV1 plugin is installed separately outside this repository. 8K pressure, sleep/wake, external displays, long-duration or 4K encoding and DRM have not been accepted.
