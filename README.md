---
description: Secure sandbox, updates and licensing for Windows applications
---

# Tevura

_Immutable Runtime Warden_

**A secure sandbox, with unified updates and licensing, for Windows applications and services.**

Tevura runs desktop applications and background services in an isolated, signed sandbox: every application starts from an immutable, verified image, shares read-only runtimes (.NET, Python, …), and may only do what its manifest declares.

## Highlights

Tevura takes over the plumbing most vendors end up building themselves, so your team can focus on the product, not on infrastructure.

* **Security by nature** – every app runs sandboxed and confined to exactly what its manifest declares, with its own virtual account, a restricted SID, Job Object limits and WFP network rules. Nothing to design or audit yourself.
* **Integrity you can trust** – each install pins its own signing certificate. Rotating it only works through an update signed with the still-valid, old certificate, and both certificates must chain to a trusted root. Every update checks the revocation list first, and there's no silent downgrade. Rolling back means uninstalling and reinstalling a signed version.
* **Seamless development** – bring your existing .NET or Rust service in with a one-line change to its startup code. No bespoke updater, license server or installer to build.
* **Easy deployments** – ship one signed image, installed through MSI and ready for Intune. Same artifact, same install, on every machine.
* **Updates on your terms** – bring your own signing root and your own on-premise update source, or use ours. Either way, every update is verified before it's installed.
* **Built-in licensing** – activation and renewal are handled for you. One less system to write and operate.
* **Audit-ready telemetry** – every sandboxed app reports to EDR/XDR out of the box. No extra instrumentation work.

## Links

|               |                                                                                                                                                                                                                                                                 |
| ------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Documentation | [![Tevura Knowledge Base](https://img.shields.io/badge/Tevura%20Knowledge%20Base-3D74E8?logo=gitbook\&logoColor=white)](https://thessia.gitbook.io/tevura/kb/)                                                                                                  |
| Source        | [![GitHub](https://img.shields.io/badge/GitHub-181717?logo=github\&logoColor=white)](https://github.com/thessia-s-r-o/tevura)                                                                                                                                   |
| License       | [![License: MPL 2.0](https://img.shields.io/badge/License-MPL--2.0-3D74E8)](https://github.com/thessia-s-r-o/tevura/blob/main/LICENSE)                                                                                                                          |
| Download      | [![GitHub](https://img.shields.io/badge/GitHub-181717?logo=github\&logoColor=white)](https://github.com/thessia-s-r-o/tevura/releases) [![NuGet](https://img.shields.io/badge/NuGet-004880?logo=nuget\&logoColor=white)](https://www.nuget.org/packages/Tevura) |
| SDK           | [![GitHub](https://img.shields.io/badge/GitHub-181717?logo=github\&logoColor=white)](https://github.com/thessia-s-r-o/tevura) [![NuGet](https://img.shields.io/badge/NuGet-004880?logo=nuget\&logoColor=white)](https://www.nuget.org/packages/Tevura)          |

## Who it's for

* **ISVs and software houses** (for example ERP vendors) that need a unified, secure way to update and license their products.
* **Internal enterprise development teams** (for example banks) that need their own signing root, on-premise distribution, and audit/compliance fit.
* **DevOps teams** _(draft – wording tbd)_ standardizing how internal Windows apps and services are packaged, updated and monitored.
