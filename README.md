# Ved

> **V2 documentation** for branch `SkilLab-Ved-V2`. Stable core is `main`; V2 changes reach it only through pull requests. See [SkilLab branches](https://github.com/spiderth0n/SkilLab/blob/SkilLabV2/docs/BRANCHES.md) and [installation on every OS](https://github.com/spiderth0n/SkilLab/blob/SkilLabV2/docs/INSTALL.md).

### A self-hosted voice AI assistant. Say **"Ved"**, ask anything, get a spoken answer.

Runs on your own machine with a local model (Ollama), or in Docker on a server. Optional free cloud models. Your voice print and data stay with you.

[![License](https://img.shields.io/badge/license-Apache%202.0-green)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.11%E2%80%933.13-blue)](pyproject.toml)
[![Based on Open Ultron](https://img.shields.io/badge/based%20on-Open%20Ultron-red)](https://github.com/codeWithNitish01/OpenUltron)
[![Built on OpenJarvis](https://img.shields.io/badge/built%20on-OpenJarvis%20(Stanford)-8c1515)](https://github.com/open-jarvis/OpenJarvis)

> **Ved is a modified version of [Open Ultron](https://github.com/codeWithNitish01/OpenUltron) by codeWithNitish01, which is built on [OpenJarvis](https://github.com/open-jarvis/OpenJarvis) from Stanford's Hazy Research.** It is renamed and repackaged as one deployable repo. It is not affiliated with or endorsed by either project. Licence and credits: [Licence and attribution](#licence-and-attribution), [NOTICE](NOTICE).
>
> **SkilLab-Ved** is copied from [Friday](https://github.com/spiderth0n/Friday) with its full history; the assistant is renamed from "Friday" to "Ved".
>
> *What I changed for SkilLab:* I copied Friday here with its full history and renamed the assistant to Ved, with "Ved" as the default wake word. I kept the old FRIDAY_* environment variables and the ./friday launcher as aliases. The Open Ultron and OpenJarvis credit above is unchanged.

## Run it

```bash
git clone -b SkilLab-Ved-V2 https://github.com/spiderth0n/SkilLab-Ved.git
cd SkilLab-Ved
./ved up
```

That is the whole command. `./ved up` uses Docker if it is installed (web UI, backend and an Ollama model server, all in containers) and otherwise runs natively. It creates `.env`, generates a random API key for the Docker stack, and prints the address:

| | |
|---|---|
| Web UI (text chat) | http://localhost:8000/ |
| Voice HUD (orb, microphone) | http://localhost:8000/ultron |

Other commands: `./ved down`, `./ved logs`, `./ved status`, `./ved doctor`. `make up` does the same as `./ved up`. On Windows use WSL, Git Bash or the native steps below.

The first start downloads a local model (default `qwen3.5:2b`, about 2 GB). The first answer after a start is slow while the model loads into memory.

## The interview

I added `ved interview` for people who have never used an AI. Ved asks about twenty short questions about how you work, and [SkilLab-RAID](https://github.com/spiderth0n/SkilLab-RAID) decides what to ask and when to stop. I kept Ved as the voice only: it gets one line at a time and never sees RAID's checklist or its confidence.

```bash
skillab-raid serve          # in one terminal
ved interview               # typed answers
ved interview --voice       # spoken; needs a microphone
```

### The interview and input in the user's language (SkilLab-Lingo, optional)

With `SKILLAB_LANGUAGE_ENGINE=on` and [SkilLab-Lingo](https://github.com/spiderth0n/SkilLab-Lingo) installed (or checked out next to Ved), Ved asks Lingo which language the person uses, in the interview and for voice or text input.

- English, Hindi, Spanish, Tamil, Arabic and Bengali: the interview runs in that language with Lingo's interview lines, as RAID does, and input goes on through the Router in that language, then Skimmer and P-Delay.
- Gujarati, Marathi and other active Lingo packs: voice and text input goes on through the Router in that language. See [SkilLab-Lingo](https://github.com/spiderth0n/SkilLab-Lingo/blob/SkilLab-Lingo-V2/README.md#languages).
- Hinglish, Chinese and other languages without an active Lingo pack: Polyglot handles them, and Ved says so in a note.
- Input whose language detection cannot name goes to Lingo's unknown-language handler: it is flagged, a short sample is kept and it is queued for review. Ved does not guess. A short reply such as "yes" or "2" is treated as an answer, not an unknown language.

The same check is on every door: `ved language "<text>"` (add `--interview` for one RAID interview turn, or `--forward` to send it on through the Router), the MCP tool `ved_language`, and HTTP `POST /v1/ved/language`. Without Lingo, or with the switch off, Ved works as before.

## Discovery intake

On V2, [`src/ultron/discovery_intake.py`](src/ultron/discovery_intake.py) provides the five-question conversational intake for the paid
[discovery package](https://github.com/spiderth0n/SkilLab/blob/SkilLabV2/docs/DISCOVERY-PACKAGE.md). `DiscoveryIntakeSession` asks for opt-in consent and acknowledgement of the privacy notice first,
then asks why and how the person uses AI, their target goal, their languages and whether to study for 7 or 14 days.
The resulting data is compatible with the Router's `discovery_study` API.

## Pick your mode

| | **Desktop** (native) | **Server / headless** (Docker) |
|---|---|---|
| Command | `./ved up --native` (on Windows add `--desktop` for the always-on listener) | `./ved up --docker` (or just `./ved up`) |
| Voice | Wake word "Ved" via the desktop listener, or the browser HUD | Browser HUD mic only (your browser captures the audio) |
| Text chat | Yes | Yes, the main use |
| Controls your PC (open apps, keys, screen reading) | Windows | No |
| Best on | **Windows and macOS**; Linux desktop | Linux server, home server, VPS |

### Desktop install (microphone and voice)

Voice needs your real microphone, so run Ved **natively on the host**. This is the recommended path on **Windows and macOS**: Docker Desktop there cannot pass your sound devices into a Linux container.

You need [uv](https://docs.astral.sh/uv/getting-started/installation/), [Node.js 22+](https://nodejs.org) (once, to build the UI), [Ollama](https://ollama.com/download) and Python 3.11 to 3.13 (uv fetches it). [Rust 1.89+](https://rustup.rs) is optional and enables the native extension (memory features).

```bash
# macOS / Linux / WSL / Git Bash
./ved up --native            # server + web UI + HUD in your browser
./ved up --desktop           # Windows (Git Bash) only: also starts the background microphone listener
```

Windows without a bash shell (PowerShell), the upstream flow:

```powershell
uv sync --extra desktop --extra voice --extra ultron-desktop --extra browser
cd frontend; npm ci; cd ..
ollama pull qwen3.5:2b
# then double-click "Start Ved.cmd"
```

`Start Ved.cmd` starts the server and the web HUD, the tray icon and the floating orb, and opens http://localhost:5173/ultron. Put a `VED_WAKE_WORD` in your environment first if you want a different word.

The background listener (tray icon, orb, always-on wake word, PC control) is **Windows-only** and was not run on a Windows machine for this release. On macOS and Linux use the browser HUD at `/ultron` for voice; `./ved up --desktop` refuses to start there.

**Docker on Linux with a microphone.** The server container does not open the microphone by itself: in Docker, voice goes through your browser. If you do want host sound devices inside the container (for example to play audio from the server), `./ved up --audio` adds `/dev/snd` and the `audio` group (`docker-compose.audio.yml`). That needs a Linux host; on Docker Desktop for Windows or macOS there is no `/dev/snd`. It has not been tested on real hardware.

### Server / headless mode (text chat from any device)

```bash
./ved up --docker        # on the server
```

- Compose runs three containers: **ved** (backend plus the built React UI on port 8000), **ollama** (local model server, not published) and a one-shot **ollama-pull** that downloads the model.
- The UI is published on `127.0.0.1` only. `.env` holds `VED_API_KEY` (random, generated for you). Open the web UI and paste the key under **Settings → API key**.
- Reach it from your laptop or phone through an SSH tunnel:
  `ssh -L 8000:localhost:8000 you@your-server`, then open http://localhost:8000/.
- Or put an HTTPS reverse proxy in front (Caddy, nginx, Traefik). Add the proxy's host name to `VED_ALLOWED_HOSTS` in `.env` and its origin (`https://ved.example.com`) to `ULTRON_ALLOWED_ORIGINS` in `docker-compose.yml`. Keep the API key set. Never expose port 8000 to the internet without HTTPS and the key.
- GPU: `./ved up --gpu` adds NVIDIA support for Ollama (needs the NVIDIA Container Toolkit).
- Data lives in the `ved-data` and `ollama-models` volumes. `./ved down --purge` deletes them after a confirmation.

**Mobile.** The web UI is responsive and installable as a PWA (use "Add to Home screen"). Text chat works on any phone through the tunnel or proxy. Browsers only allow the microphone on `localhost` or HTTPS, so voice on a phone needs the HTTPS proxy. The browser HUD layout switches to a single column below 1024 px and has a compact phone layout below 640 px.

## The wake word

The default wake word is **"Ved"**.

How it works: Ved's wake-word check transcribes short bursts of audio with a tiny offline Whisper model and looks for the word in the text. It is not openWakeWord, which has no "Ved" preset, so **any word works**, and the default also accepts common mishearings ("veds", "vedd", "veed").

- **Desktop listener:** set `VED_WAKE_WORD=computer` in `.env` (or the environment) and restart. The listener's own spelling list lives in [src/ultron/wake.py](src/ultron/wake.py).
- **Browser HUD:** open Settings, tick "Say the wake word to start" and edit **Wake word**. It is stored in your browser. Its spelling list is [frontend/src/lib/wakeWord.ts](frontend/src/lib/wakeWord.ts).
- Short words and words that sound like common speech will trigger by accident. Pick a distinctive one.

## Models

- **Local (default):** Ollama. Change `VED_MODEL` in `.env` (for example `qwen3.5:9b` on a bigger GPU).
- **Optional cloud models:** keys are optional; leave them empty to stay fully local.
  - `OPENROUTER_API_KEY` (free keys at openrouter.ai; models ending in `:free` cost nothing) enables the cloud engine for the regular chat.
  - Faster free-tier voice replies come from [OmniRoute](https://github.com/cheaper-inference/OmniRoute), a local router for NVIDIA Nemotron and OpenRouter models. It is part of the native path: `npm install -g omniroute && omniroute --no-open`, add your keys at http://127.0.0.1:20128, create a combo named exactly `ultron-free`. It is not included in the Docker stack; there Ved answers from Ollama. Ved falls back to Ollama on its own whenever OmniRoute is unreachable.
- `NVIDIA_API_KEY` (build.nvidia.com, starts with `nvapi-`) is used by OmniRoute.

## Settings (`.env`)

Copy `.env.example`, or let `./ved up` do it. It contains no secrets.

| Variable | Default | What it does |
|---|---|---|
| `VED_API_KEY` | generated | Protects the web UI and API in Docker mode |
| `VED_PORT` | `8000` | Port for the web UI |
| `VED_MODEL` | `qwen3.5:2b` | Local Ollama model |
| `VED_WAKE_WORD` | `Ved` | Wake word for the desktop listener |
| `VED_EXTRAS` | `server` | Python extras baked into the image (`server speech` adds server-side speech-to-text) |
| `VED_ALLOWED_HOSTS` | empty | Host names of a trusted reverse proxy |
| `ULTRON_CREATOR` | empty | Your name. Swapped in locally, never sent to a cloud model |
| `OPENROUTER_API_KEY`, `NVIDIA_API_KEY` | empty | Optional cloud models |

## Privacy: what leaves your machine

Ved is local-first, but a few defaults use outside services. Know them before you turn the microphone on:

- **Speech recognition in the browser HUD** defaults to "Browser": Chrome and Edge send that audio to their vendor's cloud. Switch **Settings → Ears** to **Private (local Whisper)** to keep it on your own server. In Docker that needs the speech extra: set `VED_EXTRAS=server speech` in `.env` and rebuild.
- **Ved's deep voice** uses Microsoft's online Edge text-to-speech: the text of each spoken reply is sent to Microsoft. Choose a browser voice in Settings to avoid that. (It also needs the `ultron-desktop` Python extra, which the Docker image does not install by default, so the Docker HUD uses a browser voice.)
- **Cloud models**, if you add keys, receive your chat text. Secrets, one-time codes and card numbers are redacted from tool results first.
- **Downloads:** the Ollama model, the voice-ID model (WeSpeaker, from Hugging Face) and Whisper models are fetched at first use, never stored in this repository. The optional humanoid 3D head loads three.js assets from a CDN.
- The wake-word check, voice print, speech-to-text (when set to Whisper) and screen reading run locally. Telemetry, leaderboard uploads and update pings from upstream are disabled.
- The desktop listener keeps the microphone open in the background while it runs. See [EULA.md](EULA.md) section 3.

## Hardware and size

- **Runs on:** a CPU with 8 GB of RAM works with the 2B model; a 4 GB GPU makes it faster. No GPU is required. Bigger models need more.
- **Disk:** about 2 GB for the default model, plus 1 to 2 GB for the Python environment and Whisper and voice models. A source checkout with `node_modules` and `.venv` is roughly 1 GB.
- **Repository:** about 29 MB of tracked files. The built web UI is about 3.6 MB.
- **Docker build:** compiles the Rust extension and the React UI, so the first build takes several minutes and needs network access.

## What was and was not verified

Verified on a Linux box with no microphone, GPU or Docker:

- Python backend installs (`uv sync`), starts, serves the built UI at `/` and `/ultron`, and answers chat, including the voice-brain route (tested against a stand-in Ollama server, not a real model).
- `./ved up --native` end to end, the frontend build, type-check and unit tests, the Python test suite (see CI), and the wake-word logic in both languages.

Not verified: the Docker image build and `docker compose up` (Docker was not available; CI builds the image and validates the compose files), real Ollama model answers, any microphone or speaker path, the desktop tray listener and PC control (Windows), the phone layout in a real browser, and the optional OmniRoute path.

## Development

```bash
make setup      # uv sync --extra dev --extra server
make build      # build the Rust extension (needs Rust 1.89+)
make test       # Python tests, same as CI
make lint       # ruff check + format check
make frontend   # npm ci, typecheck, vitest, build
```

CI ([.github/workflows/ci.yml](.github/workflows/ci.yml)) runs lint, the Python tests, the frontend typecheck, tests and build, `docker compose config` and a Docker image build. It needs no secrets.

## What is renamed, and what is not

Everything you see is Ved: the UI, PWA, spoken persona, prompts, wake word and docs. Internal names are unchanged so nothing breaks: the Python package `ultron`, the `ultron` command (`ved` is an alias), `ULTRON_*` and `OPENJARVIS_*` environment variables, the `~/.openjarvis` data folder and the `ultron-free` OmniRoute combo. The framework underneath (agents, memory, evals, the `ultron` CLI) is OpenJarvis's and is documented in [docs/](docs/); that documentation was renamed mechanically and may still say "Ultron" in places.

## Troubleshooting

| Symptom | Fix |
|---|---|
| `docker compose` says `VED_API_KEY is empty` | Run `./ved up` (it creates one) or set it in `.env` |
| Web UI shows 401 errors in Docker | Paste `VED_API_KEY` into Settings → API key |
| "Network error" or 403 on the HUD | Open it at `http://localhost:8000/ultron` (or via the proxy host you allowed) |
| Does not react to the wake word | Another listener may hold the microphone. Check `~/.openjarvis/desktop.log` for `Wake check:` lines |
| Slow first reply | Normal: the model loads into memory once |
| Native build prints "Rust 1.89+ not found" | Optional. Install Rust from rustup.rs and run `./ved up --native` again for memory features |

Logs: `./ved logs` (Docker), `~/.openjarvis/server.log` and `desktop.log` (native).

## Licence and attribution

- Ved is licensed under the **Apache License 2.0** ([LICENSE](LICENSE)), the same licence as Open Ultron and OpenJarvis.
- [NOTICE](NOTICE) credits **Open Ultron by codeWithNitish01** and **OpenJarvis by the OpenJarvis authors, Stanford Hazy Research and Scaling Intelligence Lab**, and lists every modification. The first git commit is the unmodified upstream snapshot, so `git diff` shows exactly what changed.
- Third-party material (a CC-BY 3.0 head scan, the CC-BY 4.0 WeSpeaker voice model, three.js, shadcn) is credited in the NOTICE and keeps its own licence.
- [EULA.md](EULA.md) is an extra end-user document: it lists what the software may access (microphone, background use, network, screen capture) and says the source stays under Apache-2.0. It is not legal advice.
