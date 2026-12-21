---
description: Secure sandbox, updates and licensing for Windows applications
---

# Tevura

_Immutable Runtime Warden_

**A secure sandbox, with unified updates and licensing, for Windows applications and services.**

Tevura runs desktop applications and background services in an isolated, signed sandbox: every application starts from an immutable, verified image, shares read-only runtimes, and may only do what its manifest declares.

* 🚫 **No ads** – not now, not ever.
* 🔒 **No telemetry** – nothing goes to us. Period.
* 📴 **No call home** – no activation checks, no device registration with us.

## Who it's for

* **ISVs and software houses** (for example ERP vendors) that need a unified, secure way to update and license their products.
* **Internal enterprise development teams** (for example banks) that need their own signing root, on-premise distribution, and audit/compliance fit.
* **DevOps teams** _(draft – wording tbd)_ standardizing how internal Windows apps and services are packaged, updated and monitored.

## Highlights

Tevura takes over the plumbing most vendors end up building themselves, so your team can focus on the product, not on infrastructure.

* **Security by design** – every app runs sandboxed with its own virtual account, a restricted SID, Job Object limits and WFP network rules, confined to exactly what its manifest declares.
* **Vibe-code friendly** – the sandbox, signed image and network rules contain the damage if AI-generated code goes wrong, so building with AI is safer, faster, more flexible and more fun: updates, licensing and signing are handled for you, so you just build the app.
* **Native network filtering** – per-app network rules enforced by Windows' own filtering platform, under each app's own identity. Default deny outbound, only what the manifest allows gets through.
* **Tamper-proof runtime** – apps run from a signed, read-only image. Every block is checked against a dm-verity style Merkle tree as it is read, so a single changed byte stops the app.
* **Seamless development** – bring your existing service in with a one-line change to its startup code. No bespoke updater, license server or installer to build.
* **Easy deployments** – ship one signed image, installed through MSI and ready for Intune. Same artifact, same install, on every machine.
* **Updates on your terms** – bring your own signing root and your own on-premise update source, or use ours. Either way, every update is verified before it's installed.
* **Built-in licensing** – activation and renewal are handled for you. One less system to write and operate.
* **Audit-ready telemetry** – every sandboxed app reports to EDR/XDR out of the box. No extra instrumentation work.
* **Safe AI access, built in** – one line of code makes a function available to AI. The signed manifest decides what AI may read, what needs care and what can change data, so nothing gets exposed by mistake.
* **Cost-effective signing** – two signatures cover an entire release, no matter how many files it has, instead of signing every executable and DLL one by one. The whole image is protected, not just its executables.

## Links

|                                                                                                |                                                                                                                                                                                                                                                                                                                                                                                                                                  |
| ---------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Documentation**                                                                              | [![Tevura Knowledge Base](.gitbook/assets/kb-badge-md.png)](https://thessia.gitbook.io/tevura/kb/)                                                                                                                                                                                                                                                                                                                               |
| **Source**                                                                                     | [![GitHub](.gitbook/assets/github-badge-md.png)](https://github.com/thessia-s-r-o/tevura)                                                                                                                                                                                                                                                                                                                                        |
| **License**                                                                                    | <p><a href="https://github.com/thessia-s-r-o/tevura?tab=License-1-ov-file"><img src=".gitbook/assets/license-badge-md.png" alt="License: BSL 1.1"></a><br><br><a href="licensing-faq.md"><img src=".gitbook/assets/licfaq-badge-md.png" alt="Licensing FAQ"></a></p>                                                                                                                                                             |
| **Download**                                                                                   | <p><a href="https://github.com/thessia-s-r-o/tevura/releases"><img src=".gitbook/assets/github-badge-md.png" alt="GitHub"></a><br><br><a href="https://apps.microsoft.com/search?query=Tevura"><img src=".gitbook/assets/msstore-badge-md.png" alt="Microsoft Store"></a><br><br><a href="https://www.powershellgallery.com/packages/Tevura"><img src=".gitbook/assets/psgallery-badge-md.png" alt="PowerShell Gallery"></a></p> |
| <p><strong>SDK</strong><br></p><ul><li>Rust</li><li>.NET</li><li>Python</li><li>Java</li></ul> | <p><a href="https://github.com/thessia-s-r-o/tevura"><img src=".gitbook/assets/github-badge-md.png" alt="GitHub"></a><br><br><a href="https://www.nuget.org/packages/Tevura"><img src=".gitbook/assets/nuget-badge-md.png" alt="NuGet"></a></p>                                                                                                                                                                                  |
