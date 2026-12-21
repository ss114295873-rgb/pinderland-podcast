#!/usr/bin/env python3
"""Build the Apple-ready Pinderland RSS feed from the Muse-hosted feed.

The Muse podcast feed carries the episodes but not the channel metadata
Apple Podcasts requires (author, primary category, language). This script
fetches that feed, preserves every episode item exactly as published
(including GUIDs and enclosure URLs), and rewrites only the channel-level
metadata Apple validates. It also mirrors the cover art as a JPEG, since
Apple requires square JPEG/PNG artwork.
"""

import io
import sys
import urllib.request
import xml.etree.ElementTree as ET

SOURCE_FEED = (
    "https://muse.ai/podcasts/feed/1497852986745376/"
    "f775e40e-f881-4eec-8fe3-053b015c001a"
)
PAGES_BASE = "https://ss114295873-rgb.github.io/pinderland-podcast"
COVER_URL = f"{PAGES_BASE}/cover.jpg"

ITUNES = "http://www.itunes.com/dtds/podcast-1.0.dtd"
ET.register_namespace("itunes", ITUNES)
ET.register_namespace("atom", "http://www.w3.org/2005/Atom")
ET.register_namespace("content", "http://purl.org/rss/1.0/modules/content/")


def fetch(url: str) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": "Pinderland feed builder"})
    with urllib.request.urlopen(request, timeout=60) as response:
        return response.read()


def set_text(parent: ET.Element, tag: str, text: str) -> ET.Element:
    element = parent.find(tag)
    if element is None:
        element = ET.SubElement(parent, tag)
    element.text = text
    return element


def main() -> int:
    root = ET.fromstring(fetch(SOURCE_FEED))
    channel = root.find("channel")
    if channel is None:
        print("source feed has no channel", file=sys.stderr)
        return 1

    # Remember the source cover before replacing it, so we can mirror it.
    source_image = channel.find(f"{{{ITUNES}}}image")
    source_cover_url = source_image.get("href") if source_image is not None else None

    set_text(channel, "title", "Pinderland")
    set_text(channel, "link", PAGES_BASE + "/")
    set_text(channel, "language", "zh-Hant")
    set_text(
        channel,
        "description",
        "好玩的心理學、發展心理學的新發現、每日新聞、科技。"
        "歡迎來我的世界，Pin it。",
    )
    set_text(channel, f"{{{ITUNES}}}author", "Pinderland")
    set_text(channel, f"{{{ITUNES}}}explicit", "false")
    set_text(channel, f"{{{ITUNES}}}type", "episodic")

    for old in channel.findall(f"{{{ITUNES}}}category"):
        channel.remove(old)
    category = ET.SubElement(channel, f"{{{ITUNES}}}category")
    category.set("text", "Education")

    if source_image is None:
        source_image = ET.SubElement(channel, f"{{{ITUNES}}}image")
    source_image.set("href", COVER_URL)

    owner = channel.find(f"{{{ITUNES}}}owner")
    if owner is None:
        owner = ET.SubElement(channel, f"{{{ITUNES}}}owner")
    set_text(owner, f"{{{ITUNES}}}name", "Pinderland")
    # No owner email: it would be public in the feed, and Apple does not
    # require it for a free show submitted through Podcasts Connect.
    email = owner.find(f"{{{ITUNES}}}email")
    if email is not None:
        owner.remove(email)

    # Some podcast parsers (including Apple's) only read channel metadata
    # that appears before the first episode item, so move every non-item
    # element ahead of the items.
    items = channel.findall("item")
    for item in items:
        channel.remove(item)
    for item in items:
        channel.append(item)

    for item in channel.findall("item"):
        set_text(item, f"{{{ITUNES}}}explicit", "false")
        set_text(item, f"{{{ITUNES}}}episodeType", "full")
        set_text(item, f"{{{ITUNES}}}author", "Pinderland")

    ET.indent(root, space="  ")
    xml_bytes = ET.tostring(root, encoding="utf-8", xml_declaration=True)
    with open("feed.xml", "wb") as handle:
        handle.write(xml_bytes)
        handle.write(b"\n")

    if source_cover_url:
        from PIL import Image

        image = Image.open(io.BytesIO(fetch(source_cover_url))).convert("RGB")
        side = min(image.size)
        left = (image.width - side) // 2
        top = (image.height - side) // 2
        image = image.crop((left, top, left + side, top + side))
        if side > 3000:
            image = image.resize((3000, 3000), Image.LANCZOS)
        elif side < 1400:
            image = image.resize((1400, 1400), Image.LANCZOS)
        image.save("cover.jpg", "JPEG", quality=90)

    print(f"wrote feed.xml with {len(channel.findall('item'))} episodes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
