# RedmiBook Pro 14 2022 Ryzen Hackintosh

[中文](README.md) | English

macOS configuration, machine patches and build tools for the Ryzen RedmiBook Pro 14 2022. This machine runs **Tahoe 26.7.2 / 25G332** with SMBIOS `MacPro7,1`, GPU candidate 32 (`VTrimZeroFloor`) and 2 GiB VRAM from the P1111 BIOS UMA menu. Metal on the 680M, the 120 Hz internal display, native Wi-Fi (AirPort_RTW89 0.7.1), battery, speakers, trackpad, an S1 Bluetooth mouse and 4K hardware-decoded playback have hardware test records. The current target is **4K video playback**; 8K pressure remains unresolved.

The repository contains a sanitized configuration and actual source build steps. Generate your own SMBIOS, extract a VBIOS from this machine's VFCT, and build the graphics and local Bluetooth compatibility plugins. There is no prebuilt EFI ready to copy. Start with the [build and trial guide](docs/build.en.md).

## Tested hardware

| Component | Configuration |
|---|---|
| CPU / memory | Ryzen 7 6800H, 8 cores and 16 threads; 16 GB LPDDR5 |
| GPU | Radeon 680M, `1002:1681` revision `02`; P1111 BIOS UMA menu set to 2 GiB (the injected VBIOS table remains 512 MiB / 128-bit; actual VRAM comes from UMA) |
| Internal display | BOE NE140QDM-NX2, 2560 × 1600, 120 Hz |
| Wi-Fi / Bluetooth | RTL8852BE `10ec:b852` / USB `0cb8:c559` |
| Audio | Conexant CX11880 `14f1:1f86`, layout 15 |
| Trackpad | ELAN2310 I2C HID `04f3:3238` |
| SSD / BIOS | KIOXIA BG5 512 GB / RMARB4B0P1111 (P1111, UMA 2G) |

The same model name may ship with a different wireless card, codec or panel. Check your hardware first; other combinations have not been tested.

## Current status

As of 2026-12-17, the system uses `MacPro7,1` and GPU candidate 32. macOS 15 results are historical; that system volume has been deleted. See the [Radeon 680M repository](https://github.com/wzh4869/Radeon-680M-Hackintosh) for graphics sources.

| Feature | Hardware checks completed |
|---|---|
| Boot / storage | Tahoe desktop; APFS write and readback passed. This machine still boots from a USB EFI |
| GPU / display | Candidate 32 boot checks, Metal function and synthetic load probes, and a 240-round VRAM churn probe passed; 2560 × 1600, 1280 × 800 HiDPI, 120 Hz |
| Wi-Fi / battery | AirPort_RTW89 0.7.1 connection through the system UI, HTTPS access and active `en0`; battery level and AC state |
| Audio / input | November 9: speakers, at least 30 seconds of Safari Bilibili playback, trackpad movement and clicks, two-/three-finger gestures; keyboard works |
| Bluetooth | November 9: S1 mouse pairing, encryption, movement, buttons, wheel and short-term reconnection after turning the mouse off and on; candidate 32 did not repeat all peripheral tests |
| Video / decode | Active switches are `-rmbmmadm -rmbvcn -rmbshared8g`; 4K hardware-decoded playback works, with the system AV1 plugin installed separately. Read-only checks during playback found no new panic/diagnostics and zero failures among large allocations in the latest 60 seconds |

**8K pressure remains unresolved.** Playing YouTube 8K in Edge still shows VTDecoder 49.8 MB output-buffer allocation failures and hopeless retries. Local optional packages — the 64 KiB fine-granularity retry (candidate 34), official AirPort_RTW89 0.8.0-BETA, unmerged PR #29 wake/reconnect experiments and the AV1 reference-reclamation package — are prepared offline only and are **not applied to this baseline**; none is required for the 4K target. Sleep/wake (especially on battery), external displays, microphone recording, camera, fingerprint, long-duration or 4K encoding, DRM and long-term stability have not been accepted. Dates and test limits are in the [validation record](docs/validation.en.md).

## Where to start

- [Build and trial guide](docs/build.en.md): dependencies, personal inputs, EFI assembly, trial from a spare USB and rollback.
- [efi/config.template.plist](efi/config.template.plist) and [acpi](acpi): machine configuration template and four SSDT sources.
- [Bluetooth patch](bluetooth/README.en.md): RTL8852B ready-stage fix for 25G332.
- [Wi-Fi notes](wifi/README.en.md): current official AirPort_RTW89 0.7.1-BETA; the directory also retains historical PR #11 source-build records.
- [Radeon 680M repository](https://github.com/wzh4869/Radeon-680M-Hackintosh): graphics source, experiments and Metal tools, pinned at commit `4ac3e05b`.
- [Component sources](docs/components.en.md): versions, attribution and configuration differences.

## License

Original code and documentation use [GPL-2.0](LICENSE). Derived source retains original attribution; third-party components retain their own licenses. The Git source tree contains no prebuilt kexts, build output, Apple system files, firmware, personal identities or raw machine logs; open-source `Lilu` and `VoodooI2C` snapshots built from pinned upstream commits via GitHub Actions are archived with their licenses and provenance as [`deps-snapshot-202612`](https://github.com/wzh4869/RedmiBook-Pro14-2022-Ryzen-Hackintosh/releases/tag/deps-snapshot-202612) Release assets.
