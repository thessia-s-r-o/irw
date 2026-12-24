# Cloud firewall

The catalogue of cloud services for the Tevura firewall. An application that may talk to a service gets a firewall rule for the addresses of that service only.

`manifest.json` has two parts. `clouds` are the services by provider and `lists` are the files with addresses that they use.

Tevura does not read this folder yet. `manifest.sig`, the signature of `manifest.json`, is added before it does.

## How a service is opened

| In the entry | What the firewall opens |
|---|---|
| `hosts` | The addresses of the named servers |
| `addresses` | The addresses that a list has for the service |
| both | `hosts`, or `addresses` when the developer allows [any account](#who-chooses-the-account) |

A whole cloud is never offered. Anybody can rent a server in Amazon EC2 or in Azure, so a rule for all of it would limit nothing.

### `{account}` and `{region}`

A name of a server can have parts that this file cannot know. They are in braces, and Tevura fills them in:

| | What it is |
|---|---|
| `{account}` | The part of the name that belongs to one customer of the provider, such as the name of a storage account |
| `{region}` | One of `regions` in the entry |

An example: the entry for Azure Storage has `{account}.blob.core.windows.net`. The application stores its files in the account `contoso`, so the firewall opens `contoso.blob.core.windows.net` on port 443.

A value is one part of the name and has no dot. The end of the name is always fixed here, so a value cannot lead to another domain.

### Who chooses the account

The developer decides in the rule of the application:

| | Who gives the account | What is opened |
|---|---|---|
| Managed | The developer, in the rule. The customer cannot change it | The server of that account |
| Custom | The customer, in the Config of the application | The server of that account |
| Any | Nobody | The `addresses` of the entry. Not every service has them |

Any opens more, and `opens` says how much:

| `opens` | Who else can be reached |
|---|---|
| `service` | The other customers of the same service, in the chosen regions where the list has them |
| `provider` | Everything the provider has at those addresses. For Cloudflare it is every website behind Cloudflare |

**Choose Managed** when all installations use your account, and **Custom** when every customer has their own. **Choose Any** only when users enter accounts nobody knows in advance, as in a tool for managing files in any storage, and limit it to regions where you can. With Any, a harmful program inside the application could send data to an account of its own.

## The manifest

A part of it, `example-voice` is an example:

```json
{
  "schema": 1,
  "serial": 4,
  "ttl": "24h",
  "lists": {
    "amazon": {
      "source": "external",
      "format": "aws-ip-ranges",
      "url": "https://ip-ranges.amazonaws.com/ip-ranges.json",
      "issuers": ["amazon"],
      "ttl": "1h"
    },
    "example-voice": {
      "source": "tevura",
      "format": "tevura-list",
      "url": "https://raw.githubusercontent.com/thessia-s-r-o/tevura/main/cloud-firewall/lists/example-voice.json",
      "version": 1,
      "sha256": "…"
    }
  },
  "clouds": {
    "amazon": {
      "label": "Amazon",
      "services": {
        "aws-s3": {
          "label": "Amazon S3",
          "addresses": {"list": "amazon", "select": {"service": "S3"}, "opens": "service"},
          "ports": [{"protocol": "tcp", "ports": "443"}]
        }
      }
    },
    "azure": {
      "label": "Azure",
      "services": {
        "azure-storage": {
          "label": "Azure Storage, blobs",
          "hosts": {"default": ["{account}.blob.core.windows.net"]},
          "addresses": {"list": "azure", "select": {"tag": "Storage"}, "opens": "service"},
          "ports": [{"protocol": "tcp", "ports": "443"}]
        }
      }
    }
  }
}
```

`serial` grows with every change, so an older manifest cannot replace a newer one.

`ttl` says how long a computer uses what it has before it asks again: minutes or hours, such as `30m`, `1h` or `24h`, from `5m` to `168h`. At the top it is for the manifest, in a list for that list. The copy is shared by all applications of the computer. When the server cannot be reached, Tevura goes on with the last copy it checked.

### `clouds`

Each provider has a `label` and its `services`. An application names a service by its id alone, such as `aws-s3`, so an id is there only once.

A service has these keys:

| Key | Meaning |
|---|---|
| `label` | The name of the service for people |
| `hosts` | The servers by place. `default` is the usual place, the others are jurisdictions or parts of the world that the provider keeps apart. Without `default` one has to be chosen |
| `regions` | What `{region}` can be |
| `addresses` | The `list`, the part of it to `select`, and what else it `opens` |
| `ports` | The ports to open. Where the list has ports too, only those in both are opened |

### `lists`

| Key | Source | Meaning |
|---|---|---|
| `source` | | `external` is the provider's own list, which Tevura reads directly from the provider. `tevura` is a list in this folder, for services whose provider publishes none that a program can read |
| `format` | both | How the file is read, see below |
| `issuers` | `external` | The certificate authorities the provider's server may have its certificate from |
| `without` | `external` | A second file of Google, whose addresses are left out |
| `version`, `sha256` | `tevura` | The version of the list and the hash of its exact bytes |

An official list has no hash here because the provider changes it at any time. A list of ours has no `ttl`: it is downloaded again when its hash in the manifest changes.

| `format` | What `select` chooses | Regions |
|---|---|---|
| `aws-ip-ranges` | A `service` of Amazon | Yes. Addresses that Amazon marks `GLOBAL` are a place of their own |
| `azure-service-tags` | A service `tag` of Azure | Where the file has the tag by region, such as `Storage.WestEurope` |
| `cloudflare-ips` | Nothing, the list has no parts | No |
| `google-ip-ranges` | Nothing, Google does not say which service has which addresses | No |
| `microsoft-365-endpoints` | The ids of `rows` | No |
| `tevura-list` | Nothing, the file is for one service | Where the file has them |

- **Azure** publishes a new file every week under a new name. `url` is therefore the page of the download. It has one link to `https://download.microsoft.com/download/…/ServiceTags_Public_<date>.json`, which Tevura follows. Both servers have to have a certificate from `issuers`.
- **Google** publishes all its addresses in `url` and those of its customers' servers in `without`. The difference is what Google uses for its own services.

## A list of ours

One file for each service, `lists/<id>.json`, with an entry of the same id in `lists` of the manifest. There is none yet. The addresses below are examples.

```json
{
  "schema": 1,
  "id": "example-voice",
  "version": 1,
  "label": "Example Voice",
  "source": "https://example.com/docs/ip-addresses",
  "checked": "2026-12-24",
  "ports": [
    { "protocol": "tcp", "ports": "443" },
    { "protocol": "udp", "ports": "10000-20000" }
  ],
  "regions": {
    "eu": { "ipv4": ["203.0.113.0/24"], "ipv6": ["2001:db8::/32"] }
  }
}
```

| Key | Meaning |
|---|---|
| `id` | The name of the file without `.json`: lower-case letters, digits and hyphens |
| `version` | A whole number from 1, one higher with every change |
| `source` | The provider's own page that states the addresses |
| `checked` | The day the list was last compared with that page |
| `ports` | One port or one range per entry, `tcp` or `udp` |
| `regions` | The addresses by region. A service without regions has `ipv4` and `ipv6` directly in the file instead |

A list is refused when it contains private, local or multicast addresses, or a range wider than /12 for IPv4 or /28 for IPv6.

## The signature

`manifest.sig` signs the exact bytes of `manifest.json` with ML-DSA-87 and the context `cloud-firewall`. `keys/` has the public keys. A signature of either one is valid:

| File | Key |
|---|---|
| `tevura-application-signing.pub` | The main key |
| `tevura-application-signing-spare.pub` | The spare key, for when the main one is lost |

The private keys are never on GitHub. To check the signature with OpenSSL 3.5 or newer:

```bash
openssl pkeyutl -verify -pubin -inkey keys/tevura-application-signing.pub \
  -in manifest.json -sigfile manifest.sig -pkeyopt context-string:cloud-firewall
```

## Proposing a change

Open a pull request with a link to the provider's page that states the change. We raise `serial` and sign the manifest before it is merged.
