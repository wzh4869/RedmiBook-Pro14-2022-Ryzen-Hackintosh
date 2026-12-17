# RTL8852BE native Wi-Fi

[简体中文](README.md)

This project's current EFI uses the official [AirPort_RTW89 0.7.1-BETA](https://github.com/FranciumOS-org/AirPort_RTW89/releases/tag/v0.7.1-BETA) release (commit `9470f4ea`) for this machine's RTL8852BE card (PCI `10ec:b852`). Network connections use the macOS Wi-Fi menu and Settings; `rtw89ctl` is a diagnostic tool.

`python3 scripts/fetch_inputs.py` downloads and verifies the official release ZIP (`AirPort_RTW89-0.7.1.zip`) and places top-level `AirPort_RTW89.kext` (with nested `AirPortRTW89Front.kext`), top-level `BroadTek.kext` 0.3.0, and `OwlyAirLinkBridge.kext` 0.1.0 copied to top level into `build/inputs/`. Owly is originally nested only inside Core; the script copies it to top level following the upstream installer so it can load separately. The nested copy inside Core stays in the bundle and is not loaded separately. See the [build guide](../docs/build.en.md) for loading order and compatibility components.

Connecting from the system menu and accessing HTTPS have been checked on the RedmiBook running macOS Tahoe, build `25G332`. Saved networks, automatic reconnection, and sleep/wake have not had dedicated checks. Other Realtek models have not been tested on hardware. Public build checks do not repeat those hardware tests.

## Components in the current release

| File | Role |
|---|---|
| `AirPort_RTW89.kext` | Main driver with `Contents/PlugIns/AirPortRTW89Front.kext`; both need loading entries |
| `BroadTek.kext` 0.3.0 | Top-level, loads before IOSkywalkFamily |
| `OwlyAirLinkBridge.kext` 0.1.0 | Top-level, loads before IOSkywalkFamily; copied by `fetch_inputs.py` from the nested Core copy |
| `IOSkywalkFamily` / `IO80211FamilyLegacy` / `AMFIPass` | Separately obtained OCLP d9604c36 compatibility packages verified and copied by `prepare_compat.py` |

## Historical PR #11 source and patch (reference only)

This directory preserves the 0.7.0-era public source build record: the source is commit `54ecd01ee1e3e5c0b378611a989b8d8c11e58579` from [FranciumOS-org/AirPort_RTW89 PR #11](https://github.com/FranciumOS-org/AirPort_RTW89/pull/11), downloaded from [hrx114514x/AirPort_RTW89](https://github.com/hrx114514x/AirPort_RTW89).

[`patches/0001-native-build.patch`](patches/0001-native-build.patch) preserves the two-file build patch used by this project:

- `Makefile`: build user-space tests and the diagnostic tool for x86_64; accept the source commit as an argument when an archive has no `.git`; sign and strictly verify the assembled Core bundle with its nested Front.
- `tools/check_kpi.py`: check direct x86_64 imports against a local KDK, allowing an Intel driver build on an Apple Silicon host.

The Linux hardware driver source and upstream bundle version are unchanged. The historical archive includes fixed Linux, MacKernelSDK, hostap, and Mbed TLS snapshots. Sources, archive hashes, and the firmware commit are recorded in [`source-lock.json`](source-lock.json).

### Historical build entry point

On macOS you need Xcode command line tools, a macOS SDK, and Python 3.9 or later; Apple Silicon hosts must also be able to run x86_64 user-space programs. Obtain Apple components yourself and keep them locally. This repository contains no Apple kexts, KDK, or firmware binaries.

1. Obtain a KDK from [Apple Developer Downloads](https://developer.apple.com/download/all/?q=Kernel%20Debug%20Kit). The existing build used KDK `15.8.1 / 24H32` for offline checks. Point `--kdk` at its `System/Library`, containing `Kernels/kernel`, `Extensions/IOPCIFamily.kext`, and `Extensions/IONetworkingFamily.kext`. Checks using a different target KDK apply to that supplied KDK; checks against the older KDK do not establish Tahoe ABI compatibility.
2. Prepare the OCLP compatibility packages in `build/inputs/` at the repository root, then run (replacing the example KDK path):

```sh
python3 wifi/build.py \
  --kdk "/path/to/KDK_15.8.1_24H32.kdk/System/Library" \
  --compat-kexts build/inputs \
  --jobs 4
```

The script downloads and verifies the pinned source archive, extracts a fresh source tree, applies the local patch, and runs upstream `make fetch-firmware` and `make bundle`. Firmware uses the source's pinned linux-firmware commit and `firmware/SHA256SUMS`; downloads remain under the ignored `wifi/build/` directory. A successful build produces `wifi/build/AirPort_RTW89.kext` (including Front), `wifi/build/rtw89ctl`, `wifi/build/build-manifest.json`, and logs. `make bundle` includes the upstream user-space tests; the script also checks the Front's direct imports against the KDK and strictly verifies the final bundle signature. The KDK check allows the upstream old-network vtable reserved slots; it does not test live kernel linking, the complete ABI, connectivity, or sleep/wake.

On 2026-11-11, this directory's standalone entry point was run from the public archive successfully: all 28 upstream user-space scenarios, native scan-request fixtures, Core/Front x86_64 architecture and KDK direct-import checks, and final strict signatures passed. The Core and Front executable SHA-256 values matched the existing hardware-tested build.

**Do not overwrite the current `build/inputs/AirPort_RTW89.kext` with output from the historical `wifi/build.py`.** The current EFI uses only the official 0.7.1-BETA release; this directory's script, patch and `source-lock.json` are retained solely as a 0.7.0 historical build record.

## Licenses and attribution

AirPort_RTW89 and this derived local patch use the upstream GPL-2.0 license. Linux driver and header licenses follow their per-file SPDX notices. hostap uses BSD-3-Clause; Mbed TLS uses Apache-2.0 or GPL-2.0-or-later; MacKernelSDK retains its original license. Copies are in [`licenses/`](licenses/). The pinned source archive retains the third-party source and per-file notices; the official release binary retains its upstream license and notices.

The extracted source's `CREDITS.md` credits the upstream authors and Linux, Realtek, AirPort_RTW88, Realtek-AirPort-Family, OpenIntelWireless, OCLP, Acidanthera, hostap, and Mbed TLS contributors. This directory packages the historical build patch used by this project.
