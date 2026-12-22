# End User License Agreement (EULA): Ved

_Last updated: 2026-12-15_

> **Template notice:** This EULA is a general-purpose template provided for convenience. It is not legal advice. Have it reviewed by a qualified lawyer before relying on it commercially.

This End User License Agreement ("Agreement") is between you ("User") and the maintainers of **Ved** ("Licensor", owner: GitHub user `spiderth0n`). By installing, running, packaging, or using Ved, including the web/PWA interface, the desktop listener and the Docker image ("Software"), you agree to this Agreement.

## 1. Relationship to the open-source license
**The source code stays under the Apache License 2.0** (see `LICENSE` and `NOTICE`). Ved is a modified version of Open Ultron by codeWithNitish01, which is built on OpenJarvis from Stanford Hazy Research. This Agreement is an extra end-user document: it does not replace the Apache License and does not restrict any right the Apache License gives you for the source code. If this Agreement and the Apache License conflict about the source code, the Apache License wins. This Agreement adds terms for **end users of built or hosted copies**, such as the Docker image or a running instance.

## 2. License grant
Subject to this Agreement, Licensor grants you a worldwide, royalty-free, non-exclusive license to install and use the Software on devices you own or control, for personal or commercial purposes.

## 3. Permissions the Software may request
Depending on how you run it and the features you switch on, Ved may use the following. Each one is granted through your operating system, browser or container settings, and you can revoke it at any time. Revoking a permission may disable related features.
- **Microphone / audio (the main one).**
  - *Web HUD:* the browser asks for microphone access. While the microphone is on, Ved listens continuously. Short bursts of speech are cut out and processed. With the default "Browser" speech recognition, your browser's own service (for example Chrome or Edge) may send that audio to its vendor's cloud. Switching "Ears" to "Whisper" in Settings sends the audio to your own Ved server instead.
  - *Desktop listener (`./ved up --desktop`, `Start Ved.cmd`):* opens your microphone and **keeps it open in the background** while it runs, waiting for the wake word ("Ved" unless you change it). The wake-word check and speech-to-text run on your own computer. After the wake word, your words are sent as text to your Ved server. A voice print of you is learned and stored locally so that Ved answers only you.
  - Audio is not recorded to disk by Ved. Turn the microphone off from the HUD, the tray icon or your operating system.
- **Background execution.** The desktop listener runs in the background with a tray icon and an always-on-top orb, and can be set to start when you log in. The Docker stack restarts itself (`restart: unless-stopped`) until you run `./ved down`. Reminders and the morning brief run in the background.
- **Network access.** The web UI and API listen on port 8000 (localhost only by default). Ved downloads models on first use (Ollama models, the voice-ID model, speech models) and may call services you configure, such as OpenRouter or NVIDIA.
- **Screen capture.** "What's on my screen" takes screenshots and reads them with a local vision model on your computer.
- **Local files, clipboard and storage.** Ved keeps its settings, memory, action log and voice print in `~/.openjarvis` (or the Docker volume). Some tools can read, move or open files and the clipboard. Actions with side effects are held until you confirm them.
- **Running local processes / controlling your PC.** On Windows, Ved can open and close apps, send keystrokes and media keys, lock the PC, and automate a browser, only when you ask it to.
- **Accounts you connect.** Gmail, Google Calendar and Telegram work only if you add your own credentials.

## 4. Your data
The Software runs locally by default. It does not send your data to the Licensor. Data does leave your computer in these cases, which you can avoid:
- text you send to a cloud model, if you configure one (OpenRouter, NVIDIA or another provider);
- the text of replies spoken with Ved's default deep voice, which uses Microsoft's online Edge text-to-speech service (choose a browser voice in Settings to avoid this);
- audio handled by your browser's built-in speech recognition (see section 3);
- downloads of models and the optional humanoid 3D head from public servers.
Any data sent to third parties is governed by their terms. You are responsible for any credentials, tokens, or secrets you provide. Voice prints are personal data: use voice features only with the consent of the people whose voices are recorded.

## 5. Acceptable use
You agree not to use the Software to:
- break the law or infringe anyone's rights;
- record or identify people without their knowledge and consent;
- access systems, accounts, or data without authorization;
- distribute malware or deliberately harmful modifications;
- expose the server to untrusted networks without an API key and HTTPS.

## 6. Third-party components
Models, packages and services you download or connect (for example Ollama models, OmniRoute, OpenRouter, NVIDIA, WeSpeaker, three.js) belong to their own authors and are subject to their own licenses. You are responsible for complying with them. See `NOTICE`.

## 7. Updates
Licensor may publish updates but has no obligation to do so. Updates are covered by this Agreement unless they ship with different terms.

## 8. No warranty
THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE, AND NON-INFRINGEMENT.

## 9. Limitation of liability
TO THE MAXIMUM EXTENT PERMITTED BY LAW, LICENSOR IS NOT LIABLE FOR ANY INDIRECT, INCIDENTAL, SPECIAL, CONSEQUENTIAL, OR PUNITIVE DAMAGES, OR FOR LOSS OF DATA, PROFITS, OR DEVICE FUNCTIONALITY, ARISING FROM USE OF THE SOFTWARE.

## 10. Termination
This Agreement ends automatically if you breach it. When it ends, stop using and uninstall the built distributions. Sections 4, 6, 8, 9, and 11 survive termination.

## 11. Governing law
This Agreement is governed by the laws of India, without regard to conflict-of-law rules, unless mandatory local law where you live says otherwise.

## 12. Contact
Questions: open an issue at https://github.com/spiderth0n/SkilLab-Ved/issues.
