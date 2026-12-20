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

## Highlights

Tevura takes over the plumbing most vendors end up building themselves, so your team can focus on the product, not on infrastructure.

* **Security by design** – every app runs sandboxed with its own virtual account, a restricted SID, Job Object limits and WFP network rules, confined to exactly what its manifest declares.
* **Native network filtering** – per-app network rules enforced by Windows' own filtering platform, under each app's own identity. Default deny outbound, only what the manifest allows gets through.
* **Tamper-proof runtime** – apps run from a signed, read-only image. Every block is checked against a dm-verity style Merkle tree as it is read, so a single changed byte stops the app.
* **Seamless development** – bring your existing service in with a one-line change to its startup code. No bespoke updater, license server or installer to build.
* **Easy deployments** – ship one signed image, installed through MSI and ready for Intune. Same artifact, same install, on every machine.
* **Updates on your terms** – bring your own signing root and your own on-premise update source, or use ours. Either way, every update is verified before it's installed.
* **Built-in licensing** – activation and renewal are handled for you. One less system to write and operate.
* **Audit-ready telemetry** – every sandboxed app reports to EDR/XDR out of the box. No extra instrumentation work.
* **Safe AI access, built in** – one line of code makes a function available to AI. The signed manifest decides what AI may read, what needs care and what can change data, so nothing gets exposed by mistake.

## Links

|               |                                                                                                                                                                                                                       |
| ------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Documentation | [![Tevura Knowledge Base](.gitbook/assets/tevura-kb-badge.png)](https://thessia.gitbook.io/tevura/kb/)                                                                                                                |
| Source        | [![GitHub](.gitbook/assets/github-badge.png)](https://github.com/thessia-s-r-o/tevura)                                                                                                                                |
| License       | [![License: MPL 2.0](<.gitbook/assets/license-badge (1).png>)](https://github.com/thessia-s-r-o/tevura/blob/main/LICENSE)                                                                                             |
| Download      | [![GitHub](.gitbook/assets/github-badge.png)](https://github.com/thessia-s-r-o/tevura/releases)    [![PowerShell Gallery](.gitbook/assets/psgallery-badge-v2.png)](https://www.powershellgallery.com/packages/Tevura) |
| SDK           | [![GitHub](.gitbook/assets/github-badge.png)](https://github.com/thessia-s-r-o/tevura)    [![NuGet](.gitbook/assets/nuget-badge.png)](https://www.nuget.org/packages/Tevura)                                          |

## Who it's for

* **ISVs and software houses** (for example ERP vendors) that need a unified, secure way to update and license their products.
* **Internal enterprise development teams** (for example banks) that need their own signing root, on-premise distribution, and audit/compliance fit.
* **DevOps teams** _(draft – wording tbd)_ standardizing how internal Windows apps and services are packaged, updated and monitored.

## Available SDKs

* Rust
* .NET
* Python
* Java
