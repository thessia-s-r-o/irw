#!/usr/bin/env bash
# Sign manifest.json: cloud-firewall/sign.sh <private key>
#
# Needs OpenSSL 3.5 or newer, the first with ML-DSA. macOS has none of its own:
# brew install openssl@3
set -euo pipefail

key=${1:?"usage: $0 <private key>"}
folder=$(cd "$(dirname "$0")" && pwd)

openssl=openssl
if command -v brew >/dev/null && prefix=$(brew --prefix openssl@3 2>/dev/null) && [ -x "$prefix/bin/openssl" ]; then
    openssl=$prefix/bin/openssl
fi
known=$("$openssl" list -signature-algorithms 2>/dev/null || true)
if [[ $known != *ML-DSA-87* ]]; then
    echo "$("$openssl" version) cannot make ML-DSA-87 signatures, install OpenSSL 3.5 or newer" >&2
    exit 1
fi

python3 "$folder/manifest.py" check

work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
"$openssl" pkeyutl -sign -inkey "$key" -in "$folder/manifest.json" -out "$work/manifest.sig"

# Only a signature that one of the published keys confirms is of any use.
for public in "$folder"/keys/*.pub; do
    if "$openssl" pkeyutl -verify -pubin -inkey "$public" -in "$folder/manifest.json" \
        -sigfile "$work/manifest.sig" >/dev/null 2>&1; then
        mv "$work/manifest.sig" "$folder/manifest.sig"
        echo "manifest.sig written, confirmed by keys/$(basename "$public")"
        exit 0
    fi
done
echo "no key in $folder/keys belongs to this private key, manifest.sig was not written" >&2
exit 1
