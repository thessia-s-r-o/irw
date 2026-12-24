# Cloud firewall lists

Address lists of cloud services for the Tevura firewall. An application that may talk to a listed service gets a firewall rule for these addresses only.

A service belongs here only when its provider publishes no list that a program can read directly. Amazon S3 and Microsoft 365 are read from Amazon and Microsoft, and services such as Cloudflare R2 or Azure Storage are opened by the name of the account's server.

There is no list yet, and Tevura does not read this folder yet.

## Files

| File | What it is |
|---|---|
| `manifest.json` | All services, each with its version and the SHA-256 of its list |
| `manifest.sig` | The signature of `manifest.json`. It comes with the first list |
| `lists/<id>.json` | The addresses of one service |
| `manifest.py` | Checks the lists and writes `manifest.json` |

## A list

The addresses below are examples.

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

## The manifest

```json
{
  "schema": 1,
  "serial": 2,
  "clouds": {
    "example-voice": {
      "file": "lists/example-voice.json",
      "version": 1,
      "sha256": "…"
    }
  }
}
```

`serial` grows with every change, so an older manifest cannot replace a newer one. The hashes are of the exact bytes of the files.

## Changing a list

1. Edit or add the file in `lists/`, raise its `version` and set `checked`.
2. Run `python3 cloud-firewall/manifest.py write`. It needs Python 3.11 or newer and nothing else.
3. Open a pull request with a link to the provider's page.

Do not edit `manifest.json` by hand.
