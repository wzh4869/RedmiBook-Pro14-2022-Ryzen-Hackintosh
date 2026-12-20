# Hardware validation summary

[中文](validation.zh-CN.md) | English | [Project README](../README.en.md)

As of **2026-12-17 (Asia/Shanghai)**, this record covers the machine listed in the [README](../README.en.md#tested-hardware). The current baseline is Tahoe 26.7.2 / 25G332, `MacPro7,1`, P1111 BIOS UMA 2 GiB and GPU candidate 32 (`VTrimZeroFloor`). Public build checks and historical hardware results are recorded separately; private raw logs are not published.

## Public build checks: 2026-12-17

On an Apple Silicon build host, the full `fetch_inputs.py`, `prepare_compat.py` and `assemble_efi.py` workflow was rerun from public dependencies and local inputs:

- All 13 pinned dependencies downloaded and verified (since 2026-12-20, `Lilu 1.7.3 (0249c3a9)` and `VoodooI2C 2.9.1 (927797d4)` are fetched from this repository's permanent `deps-snapshot-202612` Release with no GitHub authentication required). RealtekBluetoothFirmware was built locally with `make` from pinned mirror source commit `22e501a8`; its 44 source files are byte-identical to the old 1.0.2 source cache. Rebuilt binaries are not claimed to be byte-identical to the old release or earlier upstream CI artifacts.
- The three OCLP Wi-Fi compatibility archives matched pinned hashes. The assembled public EFI contains 84 content files, 26 `Kernel/Add` load entries and 16 Tahoe kernel patches; all four rebuilt SSDTs are byte-identical to the live candidate 32 machine.
- x86_64, dependency order and OpenCore 1.0.8 `ocvalidate` (`No issues found`) passed. The generated personal VBIOS produces the same 512 MiB / 128-bit injection as the candidate 32 machine's injected copy.
- Compared with the live candidate 32's 87 files, the public package omits `RmbMemoryProbe.efi`, `GoodixUSBProbe.kext` and the Darwin 24-inactive `RembrandtGfx.kext`. The assembly workflow keeps only the PS/2 keyboard plugin, removes the Broadcom plugin from IO80211FamilyLegacy and re-signs both bundles, so the PS/2 `CodeResources` are regenerated. Configuration differences are limited to the documented sanitization and omissions.
- Fetched AirPort_RTW89 Core, nested Front, top-level and nested Owly, BroadTek, SimpleHDA and PS/2 input executables match the candidate 32 versions. The 2026-12-20 `deps-snapshot-202612` snapshots for Lilu and VoodooI2C / HID passed version, `x86_64` architecture and nested-plugin checks, but are not claimed byte-identical to the earlier upstream CI builds running on the live candidate 32 machine (which was not touched or reinstalled). `RealtekBluetoothCompat.kext` and the rebuilt firmware kext are also local build outputs; byte identity with the live binaries is not claimed.
- GPU repository pinned commit `4ac3e05b1436444de3ed554a1f38d2a989087844` contains 33 public source files. An offline rebuild matches candidate 32 code and data regions, differing only in a 17-byte LC_UUID / header checksum field.

The public template difference from candidate 32 was checked item by item against the plists; the compact record is [publication-checks.json](publication-checks.json). This sync did not reinstall, replace the EFI, reboot or perform hardware acceptance on the RedmiBook. The machine still runs candidate 32 with P1111 UMA 2G; public build success and hardware boot acceptance remain separate results.

## System and historical scope

| Date | System / stage | Result |
|---|---|---|
| 2026-11-09 | Sequoia 15.8.1 / 24H32 | Correcting the GPU path and PCI revision mapping (`02 → c7`) allowed initialization; 1024 Metal compute results and 1024 rendered pixels passed readback checks, together with native Wi-Fi connectivity and battery status |
| 2026-11-09 | Tahoe 26.7.2 / 25G332 | Installed and reached the desktop; Metal, the 120 Hz display, Wi-Fi, speakers / Safari video and trackpad passed their respective checks; an S1 BLE mouse passed short pairing and input checks |
| 2026-11-10 | Retained systems | The original Sequoia system volume was deleted; only Tahoe is currently retained. Historical Sequoia success does not mean that system can still boot |
| 2026-11-11 | Tahoe, local GPU candidate 23 | 512 MiB VRAM era: combined-region allocation fallback deployed and booted; basic rendering, large-texture samples and window transitions passed; VCN was disabled at that time. This is no longer the baseline |
| 2026-12-17 | Tahoe, candidate 32 + P1111 UMA 2 GiB | 87/87 enabled files verified; startup probes, 240-round VRAM churn, pressure / light-load / 4K playback checks passed; 4K hardware-decoded playback works. **8K pressure remains unresolved** |

Local candidate numbers distinguish experiments. They are neither driver version numbers nor repository release versions.

## Candidate 32: 2026-12-17 hardware and targeted results

The machine currently uses `MacPro7,1`, candidate 32 (`VTrimZeroFloor`) and `-rmbmmadm -rmbvcn -rmbshared8g`, with the P1111 BIOS UMA menu set to 2 GiB; the injected VBIOS table remains 512 MiB / 128-bit. This round only ran read-only / probe checks on the existing validated configuration; it did not write the internal ESP or reset NVRAM.

| Check type | Result | What it establishes |
|---|---|---|
| Deployment and boot | Live enabled EFI passed 87/87 file verification; boot logs show the sentinel, VCN enable and hooks, vtrim, `pressure floor 0 MB` and allocstats; `recoveryCount=0`, `evictionWait=0` | The boot actually loaded candidate 32's 4K video-memory path |
| Synthetic load and VRAM churn | Short synthetic load and Metal probe passed after boot; 240-round VRAM churn had no allocation, command or readback failures, GPU recovery count stayed 0 | The tested allocation / command staging / reclamation paths are stable, not every application workload |
| UMA comparison | 512 MiB (candidate 33) → 1 GiB → 2 GiB improved lock-screen pressure step by step; at 2G, 185 s lock-screen peak was 40 large allocations, 0 failures, 0 hopeless retries, minimum GPU free 906.7 MiB; unlocked light load had 0 failures | 2 GiB UMA materially helps lock-screen and light-load allocation pressure |
| Edge heavy-load burst (08:41–08:47) | 3,581 large allocation failures and 2,772 hopeless retries; GPU usage peaked at 2030.4 MiB with 17.1 MiB free. The system stayed stable: recovery 0, wait 0, swap 0, no new panic / diagnostics, no display gap over 8 ms at 120 Hz; subsequent 4K playback worked | VRAM can still be exhausted under heavy load, but the system did not crash or drop below 120 Hz; this is a pressure boundary, not a complete fix |
| Read-only check (10:22) | Load 1.40, swap 0, 34,809 free pages; rtw89 0.7.1 scanning about every 31 s; vtrim active, no new diagnostics | Normal light load and Wi-Fi driver operation |
| Read-only during 4K playback (10:31) | Load 0.53 / 0.91 / 2.14, no new panic / diagnostics; 15 large allocations in the last 60 s with 0 failures; recovery 0, wait 0; `en0` online | The current 4K hardware-decoded playback target works |

**8K remains unresolved.** Edge playing YouTube 8K still shows VTDecoder 49.8 MB output-buffer allocation failures / hopeless retries. Locally prepared alternatives — candidate 34's 64 KiB fragmentation retry, AirPort_RTW89 official 0.8.0-BETA, unmerged PR #29 wake experiment and the AV1 reference-reclamation package — are offline only and **not applied to this baseline**. The system AV1 plugin is installed separately and is not part of this repository. Sleep/wake, external displays, long-duration or 4K encoding, DRM and long-term stability have not been accepted.

## Other feature scopes

Manual audio, trackpad and Bluetooth checks were performed on 2026-11-09. The candidate 32 run rechecked the GPU, internal display, Wi-Fi, battery, 4K playback and read-only boot status; it did not repeat all manual checks for those features.

| Feature | Tested scope | Still unverified |
|---|---|---|
| Display / battery | 2560 × 1600, 1280 × 800 HiDPI, 120 Hz; P1111 UMA 2 GiB VRAM; charge level and AC status read correctly | Brightness control, battery life and complete power management |
| Wi-Fi | AirPort_RTW89 0.7.1 system UI connection, HTTPS access, `en0` online; read-only check shows scans about every 31 s | Dedicated checks for saved networks, automatic reconnection and sleep/wake |
| Audio / video playback | 2026-11-09 built-in speakers and at least 30 seconds of continuous Bilibili playback with sound in Safari; candidate 32 enables VCN and 4K hardware-decoded playback works | 8K still fails; microphone recording, headphone switching, long-duration or 4K encoding, DRM |
| Trackpad | 2026-11-09 movement, mechanical clicks, tap-to-click, two-finger right-click and two-/three-finger gestures | Every gesture in every application and long-term stability; candidate 32 did not repeat all manual checks |
| Bluetooth | 2026-11-09 the 25G332 readiness patch was active; S1 pairing, encryption, movement, buttons, scrolling and short reconnection after power-off worked | Candidate 32 did not repeat all peripheral tests; Bluetooth headphones, other peripherals, high-throughput BLE, sleep and long-term stability |
| Camera / fingerprint | Hardware IDs identified | Functional validation; Touch ID is not listed as supported |

The full upstream test suite, complete machine validation, long-duration workloads, sleep/wake and external displays have not been validated. Results apply to this machine, these system builds and the listed execution paths; they do not establish automatic compatibility with future macOS updates.

## History: candidate 23 and the 2026-11-11 public build

The following is retained as history from the 512 MiB VRAM era with VCN disabled (candidate 23); it is **not the current baseline**.

On 2026-11-11, rebuilds from pinned public dependencies and local inputs assembled 73 content files, 24 load entries and 16 Tahoe kernel patches. All four SSDTs matched the machine's originals byte-for-byte; x86_64, dependency order and OpenCore 1.0.5 `ocvalidate` passed. Bluetooth native / ASan / UBSan checks and 28 upstream Wi-Fi userspace scenarios passed; the optional UMA tool passed its existing entry tests and x86_64 UEFI build.

Candidate 23 changed only the GPU binary and boot configuration to add a controllable combined-region mode, retaining the previous render-command staging implementation. Successful native allocations kept their original result; on native failure with the fallback switches enabled, Apple's native type 2 allocator assembled fragments across the full range. No kernel imports were added; VCN remained disabled.

| Check type | Result | What it establishes |
|---|---|---|
| Build / static checks | Build, native symbols, compiled ABI, `ocvalidate` and verification of 74 EFI boot files passed | The candidate build and deployed content match expectations; this is not complete compatibility validation |
| Offline native allocator replay | Synthetic fragmentation produced lower-region failure / full-range success; parsing of 6512 pages, size trimming, release and rollback after an oversized failure passed | Production fallback and matching native machine code behave as expected in synthetic layouts; this does not replace hardware GPU mapping checks |
| Basic Metal hardware checks | 1024 compute results and all 1024 pixels of a 32 × 32 image were correct; the 1294-byte render writer matched the expected staging implementation | Basic compute and rendering correctness, and activation of the existing command-write change |
| Large-texture hardware checks | Held 1 / 3 / 6 Private RGBA16Float textures at 2182 × 1394, with three rounds per stage; all 480 pixel samples were correct | Sample correctness for the tested texture path, not exhaustive coverage of textures or WindowServer resources |
| Window transitions | 15 transitions among five applications and 6 Finder / Safari transitions; foreground application and main-window visibility verified on the same desktop | All 21 operations occurred; this does not directly measure visual smoothness or FPS |
| Combined-region runtime record | One WindowServer request rounded to 851968 bytes; the lower region had 720896 and the upper region 131072 bytes available. Neither was sufficient alone, their sum was exact, and the allocation returned success | At least one matching hardware fallback succeeded; subsequent pixels were not linked to that resource, and no final fallback record for a request of at least 16 MiB was captured |

Accumulated GPU memory reclamation wait was 131.693 ms for the five-application round and 68.067 ms for the Finder / Safari round. GPU recovery count was 0 in both. These are cumulative counters for each stage, not per-frame stutter durations. Pages, warm-up and time since boot differed from the previous candidate, so these measurements do not yield a controlled improvement percentage or FPS.

See [component and configuration sources](components.en.md) for attribution and the pinned GPU reference revision. Foundational driver capabilities come from upstream; machine validation and local experimental changes are recorded separately.
