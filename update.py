"""Build a public Mihomo IP rule set using only OpenAI's public endpoints."""
import ipaddress
import json
import re
import time
import urllib.request
from pathlib import Path

VOICE = "https://openai.com/chatgpt-voice.json"
SIP = "https://developers.openai.com/api/docs/guides/voice-sip"
OUTPUT = Path(__file__).with_name("openai-realtime-media.yaml")


def fetch(url):
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; OpenAI-Voice-Rules/1.0)"})
            with urllib.request.urlopen(req, timeout=30) as response:
                return response.read().decode("utf-8")
        except OSError:
            if attempt == 2:
                raise
            time.sleep(5 * (attempt + 1))


def parse(voice, sip):
    addresses = set()
    for entry in json.loads(voice)["prefixes"]:
        network = ipaddress.ip_network(entry.get("ipv4Prefix") or entry["ipv6Prefix"])
        if not network.is_global or network.prefixlen != network.max_prefixlen:
            raise ValueError("Unexpected voice prefix, review upstream changes")
        addresses.add(network)

    blocks = re.findall(r"SRTP traffic over UDP to and from the following CIDRs:\s*<ul[^>]*>(.*?)</ul>", sip, re.S | re.I)
    ranges = set()
    for block in blocks:
        items = re.findall(r"<code[^>]*>([^<>]+)</code>", block)
        if not items or len(items) != block.count("<li"):
            raise ValueError("Unexpected SIP list format")
        group = {ipaddress.ip_network(item.strip()) for item in items}
        if any(not n.is_global or n.prefixlen < (24 if n.version == 4 else 64) for n in group):
            raise ValueError("Invalid or unusually broad SIP range")
        if ranges and group != ranges:
            raise ValueError("Conflicting SIP lists")
        ranges = group
    if not 500 <= len(addresses) <= 10000 or not 5 <= len(ranges) <= 32:
        raise ValueError("Unexpected source size")
    return addresses | ranges


def render(networks, previous):
    old = {ipaddress.ip_network(line[4:]) for line in previous.splitlines() if line.startswith("  - ")}
    if old and (len(old - networks) > len(old) * .2 or len(networks) > len(old) * 1.5):
        raise ValueError("Large change, review manually before publishing")
    return "payload:\n" + "".join(f"  - {n}\n" for n in sorted(networks, key=lambda n: (n.version, n)))


if __name__ == "__main__":
    networks = parse(fetch(VOICE), fetch(SIP))
    old = OUTPUT.read_text(encoding="utf8") if OUTPUT.exists() else ""
    data = render(networks, old)
    print(f"{len(networks)} unique prefixes, changed={old != data}")
    if old != data:
        temp = OUTPUT.with_suffix(".tmp")
        temp.write_text(data, encoding="utf8", newline="\n")
        temp.replace(OUTPUT)
