# Cloud firewall

The catalogue of cloud services for the Tevura firewall. An application that may talk to a service gets a firewall rule for the addresses of that service only.

`manifest.json` says where the addresses of each service come from:

| `source` | Where the addresses come from |
|---|---|
| `external` | The provider's own list, which Tevura reads directly from the provider |
| `account` | No list. The service is opened by the name of the account's server |
| `tevura` | A list in this folder, for services whose provider publishes no list that a program can read directly |

Tevura does not read this folder yet. `manifest.sig`, the signature of `manifest.json`, is added before it does. The signature is ML-DSA-87, made with a key that is never on GitHub.

## The manifest

The entry `example-voice` is an example.

```json
{
  "schema": 1,
  "serial": 2,
  "ttl": "24h",
  "clouds": {
    "aws-s3": {
      "label": "Amazon S3",
      "source": "external",
      "format": "aws-ip-ranges",
      "url": "https://ip-ranges.amazonaws.com/ip-ranges.json",
      "issuers": ["amazon"],
      "ttl": "1h",
      "select": { "service": "S3" },
      "ports": [{ "protocol": "tcp", "ports": "443" }]
    },
    "azure-storage": {
      "label": "Azure Storage",
      "source": "account",
      "hosts": { "default": "{account}.blob.core.windows.net" },
      "ports": [{ "protocol": "tcp", "ports": "443" }]
    },
    "example-voice": {
      "label": "Example Voice",
      "source": "tevura",
      "format": "tevura-list",
      "url": "https://raw.githubusercontent.com/thessia-s-r-o/tevura/main/cloud-firewall/lists/example-voice.json",
      "version": 1,
      "sha256": "…"
    }
  }
}
```

`serial` grows with every change, so an older manifest cannot replace a newer one.

`ttl` says how long a computer uses what it has before it asks again: minutes or hours, such as `30m`, `1h` or `24h`, from `5m` to `168h`. At the top it is for the manifest, in an entry for the provider's list. The copy is shared by all applications of the computer. When the server cannot be reached, Tevura goes on with the last copy it checked.

| Key | Source | Meaning |
|---|---|---|
| `format` | `external`, `tevura` | How the file is read: `aws-ip-ranges`, `microsoft-365-endpoints` or `tevura-list` |
| `issuers` | `external` | The certificate authorities the provider's server may have its certificate from |
| `select` | `external` | The part of the list that belongs to the service: a `service` of Amazon, or the ids of `rows` of Microsoft 365 |
| `ports` | `external`, `account` | The ports to open. Where the provider's list has ports too, only those in both are opened |
| `hosts` | `account` | The server of an account, `default` and one for each jurisdiction the provider has |
| `version`, `sha256` | `tevura` | The version of the list and the hash of its exact bytes |

An official list has no hash here because the provider changes it at any time. A list of ours has no `ttl`: it is downloaded again when its hash in the manifest changes.

## A list of ours

One file for each service, `lists/<id>.json`. There is none yet. The addresses below are examples.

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

## Making a change

1. Edit the entry in `manifest.json`, or the file in `lists/`. For a list, raise its `version` and set `checked`.
2. Run `git fetch origin main` and `python3 cloud-firewall/manifest.py write`. It enters the lists into the manifest, raises `serial` and checks everything. It needs Python 3.11 or newer and nothing else.
3. Open a pull request with a link to the provider's page.
4. A maintainer signs the manifest in the pull request with `cloud-firewall/sign.sh` and the path of the key.
