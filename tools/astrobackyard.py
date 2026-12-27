"""Relate the 18 published review images to their source pages and optional comparisons."""
from hashlib import sha256
from io import BytesIO
import re

from check_components import F, correlation
from check_supplement import require, table, tokens

# A single review of the SQA130 also cites a separate manufacturer's report.
REVIEWS = {
    "ABY-2": ("25", "27-2 33-1 33-2 33-3 34-1 34-2"),
    "ABY-3": ("78", "100-1 100-2"),
    "ABY-4": ("79", "101-1 101-2"),
    "ABY-5": ("82", "102-2"),
    "ASK-1": ("71", "102-1 103-1 103-2 104-1 104-2 105-1 105-2"),
}
STREAM = "https://www.flickr.com/photos/143103129@N03/"
# (panel, photo id, title, upload, displayed exposure, preview size)
GALLERY = (
    ("104-1", "55313047523", "Crescent Nebula", "June 4", "228 x 300-seconds", (819, 1024)),
    ("104-2", "55320219805", "Eagle Nebula", "June 7", "50 x 180-seconds", (1023, 646)),
    ("105-1", "55324738613", "Lion Nebula", "June 9", "120 x 300-seconds", (1024, 685)),
    ("104-2", "55301552708", "Smart Telescope Edition", "May 29", "180 x 30 seconds", (819, 1024)),
)


def check_uses(sources, groups):
    credits = table(F / "credit-sources.csv", "顺序")
    panels = table(F / "panels.csv", "分幅号")
    labels = []
    for key, (index, ids) in REVIEWS.items():
        credit = credits[index]
        require(sources[key]["入口"] == credit["网址"], key)
        if key != "ASK-1":
            require(sources[key]["SHA256"] == credit["SHA256"], key)
        for ref in ids.split():
            p = panels[ref]
            require(p["来源键"] == credit["书目或另查键"] and
                    p["原图址"].startswith("https://astrobackyard.com/wp-content/uploads/"), ref)
            labels.append(p["图号"] + p["分幅"])
    require(len(set(labels)) == 18 and sorted(labels) == sorted(tokens(groups["ABY"]["版位与分项"]))
            and groups["ASK"]["版位与分项"] == "89右", "review vs manufacturer")
    require(sources["ABY-6"]["入口"] == "https://astrobackyard.com/ngc-6888-crescent-nebula/", "NGC 6888")
    for i, (_, photo, *_) in enumerate(GALLERY, 7):
        page, image = (sources[f"ABY-{n}"] for n in (i, i+4))
        require(page["入口"] == STREAM + photo + "/" and page["查验版本"] == "网页快照" and
                image["查验版本"] == "配图快照" and re.fullmatch(
                    r"https://live\.staticflickr\.com/65535/" + photo + r"_[a-f0-9]{10}_b\.jpg",
                    image["入口"]), photo)


def phrases():
    result = {
        "ABY-2": ["Trevor Jones", "ED102", "veil nebula", "orion nebula"],
        "ABY-3": ["Trevor Jones", "Esprit 100", "Eastern Veil", "Triangulum Galaxy"],
        "ABY-4": ["Trevor Jones", "RedCat 51", "SkyGuider Pro"],
        "ABY-5": ["Trevor Jones", "RedCat 71", "original William Optics RedCat 51"],
        "ABY-6": ["Trevor Jones", "Crescent Nebula", "ZWO ASI2600MC Air + Askar SQA130"],
        "ASK-1": ["sample Zygo test report", "Trevor Jones", "aberration inspector", "PixInsight",
                  "cropped and resized for the article", "Flickr page", "Eagle Nebula", "Lion Nebula"],
    }
    for i, (_, _, title, date, times, _) in enumerate(GALLERY, 7):
        result[f"ABY-{i}"] = [title, "AstroBackyard", "Uploaded on "+date+", 2026", times,
                              "All rights reserved"]
    result["ABY-10"].append("S30 Pro")
    return result


def check_links(k, blob, sources):
    if k in REVIEWS or k == "ABY-6":
        panels = table(F / "panels.csv", "分幅号")
        keys = {ref for _, refs in REVIEWS.values() for ref in refs.split()}
        found = {ref for ref in keys if panels[ref]["原图址"].encode() in blob}
        expected = {"104-1"} if k == "ABY-6" else set(REVIEWS[k][1].split())
        if k == "ABY-5":
            expected.add("101-2")  # shown again in the RedCat 71 review
        require(found == expected, (k, found))
        if k == "ASK-1":
            require(f'href="{STREAM}"'.encode() in blob, k)
    for i in range(7, 11):
        if k == f"ABY-{i}":
            for field, n in (("url", i), ("image", i+4)):
                value = sources[f"ABY-{n}"]["入口"].encode()
                tags = re.findall(rb"<meta\b[^>]*>", blob)
                require(any(b'property="og:'+field.encode()+b'"' in tag and
                            b'content="'+value+b'"' in tag for tag in tags), (k, field))


def compare(data, directory):
    from PIL import Image, ImageChops, ImageFilter, ImageStat

    def detail(im):
        g = im.convert("L")
        return ImageChops.subtract(g, g.filter(ImageFilter.GaussianBlur(3)), scale=2, offset=128)

    def score(a, b):
        return (correlation(a.convert("L").tobytes(), b.convert("L").tobytes()),
                sum(ImageStat.Stat(ImageChops.difference(a, b)).mean)/3,
                correlation(detail(a).tobytes(), detail(b).tobytes()))

    def verify(values, target):
        require(all(abs(v-w) <= tol for v, w, tol in zip(values, target, (.0005, .06, .004),
                                                          strict=True)), (values, target))

    panels = table(F / "panels.csv", "分幅号")
    for _, ids in REVIEWS.values():
        for ref in ids.split():
            raw = (directory / (ref+".img")).read_bytes()
            require(sha256(raw).hexdigest() == panels[ref]["对照件SHA256"], ref)
    whole = [(0.99770, 2.49, .96252), (.70458, 19.93, -.00014),
             (.99322, 2.64, .86745), (.52659, 20.20, -.00322)]
    # Estimated mappings from 360 by 450 output coordinates to each Flickr preview.
    fields = {1: ((.29589, .06503, 400.47, 54.25), (.99253, 6.44, .82661)),
              3: ((.17014, .24147, 528.53, 186.60), (.97335, 11.44, .73236))}
    for i, (ref, photo, *_, size) in enumerate(GALLERY):
        a = Image.open(directory / (ref+".img")).convert("RGB")
        b = Image.open(BytesIO(data[f"ABY-{11+i}"])).convert("RGB")
        require(b.size == size and a.size == ((1200, 802) if i == 2 else (1200, 1500)), ref)
        verify(score(a.resize(size, Image.Resampling.LANCZOS), b), whole[i])
        if i in fields:
            (m, n, x, y), target = fields[i]
            q = a.resize((360, 450), Image.Resampling.LANCZOS)

            def sample(dx, dy):
                matrix = (m/.3, -n/.3, x+dx, n/.3, m/.3, y+dy)
                crop = b.transform(q.size, Image.Transform.AFFINE, matrix, Image.Resampling.BICUBIC)
                return score(q, crop)

            verify(sample(0, 0), target)
            require(all(sample(dx, dy)[2] < .61 for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))), photo)
    print("Checked 18 panel files, four previews, two aligned regions and eight shifted controls.")
