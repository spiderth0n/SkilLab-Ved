---
title: Downloads
description: Download the Ved desktop app, browser app, CLI, or Python SDK
---

# Downloads

Ved runs entirely on your hardware. Choose the interface that fits your workflow.

---

## Desktop App

The desktop app is a native window for the Ved chat UI. All inference and backend
processing happens on your local machine — the app connects to the backend you start locally.

!!! info "Backend required"
    Start the backend before opening the desktop app. The quickstart script handles everything:
    ```bash
    git clone -b SkilLab-Ved-V2 https://github.com/spiderth0n/SkilLab-Ved.git && cd SkilLab-Ved
    ./scripts/quickstart.sh
    ```

### Download

> **Upstream downloads:** the binary downloads and releases linked here are published by the upstream [Open Ultron](https://github.com/codeWithNitish01/OpenUltron) project. To run SkilLab-Ved V2, follow the [Ved README](../README.md).

| Platform | Download | Notes |
|----------|----------|-------|
| macOS (Universal) | [:material-download: **Ved.dmg**](https://github.com/codeWithNitish01/OpenUltron/releases/latest/download/Ultron_universal.dmg) | Apple Silicon + Intel |
| Windows (x64) | [:material-download: **Ved-setup.exe**](https://github.com/codeWithNitish01/OpenUltron/releases/latest/download/Ultron_x64-setup.exe) | Windows 10+ |
| Windows (ARM64) | [:material-download: **Ved-arm64-setup.exe**](https://github.com/codeWithNitish01/OpenUltron/releases/latest/download/Ultron_arm64-setup.exe) | Windows 11 on ARM |
| Linux (DEB) | [:material-download: **Ved.deb**](https://github.com/codeWithNitish01/OpenUltron/releases/latest/download/Ultron_amd64.deb) | Ubuntu, Debian |
| Linux (RPM) | [:material-download: **Ved.rpm**](https://github.com/codeWithNitish01/OpenUltron/releases/latest/download/Ultron_x86_64.rpm) | Fedora, RHEL |
| Linux (AppImage) | [:material-download: **Ved.AppImage**](https://github.com/codeWithNitish01/OpenUltron/releases/latest/download/Ultron_amd64.AppImage) | Any distro |

!!! tip "All releases"
    Browse all versions on the [GitHub Releases](https://github.com/codeWithNitish01/OpenUltron/releases) page.

### macOS: "app is damaged" fix

macOS Gatekeeper quarantines apps downloaded from the internet that aren't notarized
by Apple. If you see **"Ved is damaged and can't be opened"**, run this in
Terminal to clear the quarantine flag:

```bash
xattr -cr /Applications/Ved.app
```

Then open the app normally. If you installed from the DMG but haven't moved it to
`/Applications` yet, point the command at wherever the `.app` bundle is:

```bash
xattr -cr ~/Downloads/Ved.app
```

!!! note
    This is standard for open-source macOS apps distributed outside the App Store.
    The command removes the quarantine extended attribute — it does not modify the app.

### What's included

The desktop app provides:

- **Full chat UI** — same interface as the browser app, in a native window
- **Energy monitoring** — real-time power consumption tracking
- **Telemetry dashboard** — token throughput, latency, and cost comparison vs. cloud models
- **System tray** — quick access without keeping a terminal open

The backend (Ollama, Python API server, inference) runs separately on your machine.

### Build from source

```bash
git clone -b SkilLab-Ved-V2 https://github.com/spiderth0n/SkilLab-Ved.git
cd SkilLab-Ved/frontend
npm install
npm run tauri build
```

The built installer will be in `frontend/src-tauri/target/release/bundle/`.

---

## Browser App, CLI and Python SDK

These interfaces are installed and started as described in the [Installation guide](getting-started/installation.md).

<a id="browser-app"></a><a id="one-command-setup"></a><a id="manual-setup"></a><a id="cli"></a><a id="install"></a><a id="verify"></a><a id="first-commands"></a><a id="python-sdk"></a><a id="quick-example"></a><a id="with-agents-and-tools"></a><a id="composition-layer"></a>

- [Browser App](getting-started/installation.md#browser-app)
- [CLI](getting-started/installation.md#cli)
- [Python SDK](getting-started/installation.md#python-sdk) and the [Python SDK guide](user-guide/python-sdk.md)

### What you get

- **Chat interface** — markdown rendering, streaming responses, conversation history
- **Tool use** — calculator, web search, code interpreter, file I/O
- **System panel** — live telemetry, energy monitoring, cost comparison vs. cloud models
- **Dashboard** — energy graphs, trace debugging, cost breakdown
- **Settings** — model selection, agent configuration, theme toggle
