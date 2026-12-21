"""Build the self-contained Pages artifact from the public Luma attendance label."""
from html.parser import HTMLParser
from pathlib import Path
import base64
import json
import re
from urllib.request import Request, urlopen

EVENT = "https://luma.com/8al1pfmi"


class GoingLabel(HTMLParser):
    def __init__(self):
        super().__init__()
        self.counts = set()

    def handle_data(self, data):
        match = re.fullmatch(r"([0-9]+(?:,[0-9]{3})*)\s+Going", data.strip())
        if match:
            self.counts.add(int(match[1].replace(",", "")))


def build():
    page = Path("index.html").read_text()
    font = base64.b64encode(Path("assets/shipmas.woff2").read_bytes()).decode("ascii")
    art = [Path(f"assets/{name}.svg").read_text() for name in ("gift", "letter", "laptop", "registration")]
    css = Path("assets/shipmas.css").read_text().replace("SHIP_FONT", font)
    script = Path("assets/shipmas.js").read_text().replace("SHIP_ART", json.dumps(art))
    page = page.replace("</style>", css + "</style>", 1)
    page = page.replace("  let lastDay;", script + "\n  let lastDay;", 1)
    marker = '<span class="count" data-luma-going>'
    if marker in page:
        request = Request(EVENT, headers={"User-Agent": "Mozilla/5.0 (compatible; MonospaceKiosk/1.0)", "Accept-Language": "en-US,en;q=0.9"})
        with urlopen(request, timeout=25) as response:
            if response.geturl().rstrip("/") != EVENT:
                raise ValueError("Unexpected Luma redirect")
            labels = GoingLabel()
            labels.feed(response.read().decode("utf-8"))
            labels.close()
        if len(labels.counts) != 1:
            raise ValueError("Missing or inconsistent public Going label")
        count = labels.counts.pop()
        page, matches = re.subn(re.escape(marker) + r"[0-9]+</span>",
                                f"{marker}{count}</span>", page)
        if matches != 1:
            raise ValueError("Expected one attendance counter")
        print(f"Public Luma attendance: {count} Going")
    output = Path("_site")
    output.mkdir(exist_ok=True)
    artwork_slot = '<div class="art" aria-hidden="true"></div>'
    if page.count(artwork_slot) != 1:
        raise ValueError("Expected one slot for the door welcome illustration")
    artwork = base64.b64encode(Path("assets/shared-table.webp").read_bytes()).decode("ascii")
    door = page.replace(
        artwork_slot,
        '<div class="art" aria-hidden="true">'
        f'<img class="shared-table" src="data:image/webp;base64,{artwork}" alt="">'
        '</div>',
    )
    # Only the door artifact receives tablet protection. Reception stays byte-identical.
    door = door.replace('</style>', Path('assets/door-protection.css').read_text() + '\n</style>', 1)
    door = door.replace('</body>', '<script>\n' + Path('assets/door-protection.js').read_text() + '</script>\n</body>', 1)
    if len(door.encode('utf-8')) > 2 * 1024 * 1024:
        raise ValueError("Door artifact exceeds the offline receiver limit")
    (output / "index.html").write_text(door)

    reception = page.replace(
        '<div class="stack"><span class="eyebrow">MEMBER ACCESS</span><strong>會員請刷卡</strong></div>',
        '<div class="stack reception-welcome"><span class="eyebrow">WELCOME TO MONOSPACE</span>'
        '<strong>歡迎來到 Monospace</strong><span class="reception-note">你的工作、交流與創作基地</span></div>',
    ).replace('VISITORS / LINE', 'START HERE / LINE').replace('訪客預約・諮詢', '空間諮詢')
    reception = reception.replace('data-role="door"', 'data-role="reception"')
    reception = reception.replace(
        '<strong>空間諮詢</strong>',
        '<strong>空間諮詢</strong>'
        '<span class="reception-contact-note">掃碼加入 LINE，開始聯繫</span>',
    )
    if reception == page or 'reception-welcome' not in reception:
        raise ValueError("Reception footer template changed")
    reception = reception.replace('</style>', """
.entry {grid-template-columns: 1.2fr 1fr}
.entry .visitor {gap:1.6vw;padding-left:2.5vw}
.entry .visitor strong {font-size:2.25vw;white-space:nowrap}
.reception-welcome strong {font-size:2.8vw}
.reception-note {font-size:1.65vw;color:#c5d6df}
.reception-contact-note {font-size:1.4vw;color:#c5d6df}
</style>""", 1)
    if len(reception.encode()) > 2 * 1024 * 1024:
        raise ValueError("Reception exceeds offline size limit")
    reception_dir = output / "boards" / "reception-1107"
    reception_dir.mkdir(parents=True, exist_ok=True)
    (reception_dir / "index.html").write_text(reception)


if __name__ == "__main__":
    build()
