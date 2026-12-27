"""Check the APM evidence links and recompute the proposed text tables offline."""
from decimal import Decimal as D
from hashlib import sha256
from pathlib import Path
import argparse

from check_bibliography import ROOT, S00, SOURCE, read, require

CASES = ROOT / "research/cases"
FIGURES = ROOT / "review/figures"
TEXT = (FIGURES / "APM-tables.md").read_text(encoding="utf-8")
REPORT = (CASES / "M01-140.md").read_text(encoding="utf-8")


def evidence():
    rows = read(CASES / "APM-sources.csv")
    require([r["证据键"] for r in rows] == [f"AP{n:02}" for n in range(1, 28)], "AP keys")
    index = {r["定位ID"] for r in read(S00)}
    old = {r["模块内键"]: r["原址"] for r in read(SOURCE)}
    matches = {2: 93, 3: 87, 4: 86, 5: 84, 6: 85, 15: 91, 19: 95, 21: 88, 22: 92, 23: 89}
    for n, r in enumerate(rows, 1):
        url = r["网址"]
        require(set(r["定位ID"].split("|")) <= index and url.startswith("https://"), n)
        require(bool(r["字节"]) == bool(r["SHA256"]) == (r["读取层级"] in {"原页或文件", "存档原页"}), n)
        if r["SHA256"]:
            require(len(bytes.fromhex(r["SHA256"])) == 32 and int(r["字节"]) > 0, n)
        if n in matches:
            require(url == old[f"E/{matches[n]}"], (n, url))
        if n > 1:
            require(url in REPORT + TEXT, n)
    require(len({r["网址"] for r in rows}) == 25 and sum(bool(r["字节"]) for r in rows) == 16,
            "document counts")
    require(old["C/C-N24"] == old["E/95"] == old["原/95"], "same post")
    require(len({rows[i - 1]["网址"] for i in (11, 13, 14)}) == 1, "page 3")
    links = {int(r["figure"]): r for r in read(FIGURES / "rights.csv")}
    for no, image in [(25, 56), (26, 59), (73, 55), (74, 58), (76, 60)]:
        require(links[no]["image_id"] == f"T07-F{image:04d}", no)
    return {r["证据键"]: r for r in rows}


def prices():
    rows = read(CASES / "APM-prices.csv")
    amounts = {}
    for r in rows:
        tag, diameter, f = r["套装代号"], int(r["口径mm"]), r["调焦座英寸"]
        key = (tag, diameter, f, r["减焦镜规格"])
        require(key not in amounts and r["证据键"] == "AP19", key)
        require(r["镜箱"] == ("不含箱" if diameter == 140 else "含箱"), key)
        require(int(r["系统标称片数"]) == (5 if tag == "UO" else 6), key)
        require(r["报价焦比"] == {107: "4.87", 140: "5.25", 152: "6"}[diameter], key)
        amounts[key] = int(r["标价USD"])
    require(len(amounts) == 10, "price rows")
    keys = set()
    matrix = TEXT.split("## 图 26 备选")[1].split("## 图 74 备选")[0]
    for line in matrix.splitlines():
        if not line.startswith(("|SST ", "|UO ", "|LZOS ")):
            continue
        pair, f, case, m63, m82 = line.strip("|").split("|")
        tag, dia = pair.split()
        require(case == ("不含箱" if dia == "140" else "含箱"), pair)
        for model, value in (("M63", m63), ("M82", m82)):
            key = (tag, int(dia), f, model)
            if value == "未列":
                require(key not in amounts, key)
            else:
                require(key not in keys and amounts[key] == int(value.replace(",", "")), key)
                keys.add(key)
    require(keys == set(amounts), "price matrix")
    diffs = [amounts["SST", 107, "3", "M82"] - amounts["SST", 107, "3", "M63"]]
    diffs += [amounts["UO", dia, "3.7", "M63"] - amounts["UO", dia, "2.5", "M63"]
              for dia in [140, 152]]
    diffs += [amounts["LZOS", 152, "3.7", "M63"] - amounts["UO", 152, "3.7", "M63"]]
    diffs += [amounts["LZOS", 152, "3.5", m] - amounts["LZOS", 152, "3.7", m]
              for m in ("M63", "M82")]
    require(diffs == [100, 500, 500, 5500, 800, 800], diffs)
    subtotal = []
    for f in ("2.5", "3.7"):
        amount = amounts["UO", 140, f, "M63"]
        fee = amount * D("0.08")  # seller's illustrative allowance, not an invoice
        subtotal.append(amount + fee)
        line, = [s for s in matrix.splitlines() if s.startswith(f"|{f}|M63 套装，不含箱|")]
        cols = line.strip("|").split("|")
        require(len(cols) == 6 and "未列增值税" in cols[3], f)
        require([D(cols[i].replace(",", "")) for i in (2, 4, 5)] ==
                [amount, fee, amount + fee], line)
    require(subtotal == [3132, 3672] and subtotal[1] - subtotal[0] == 540, subtotal)
    print("USD price differences", diffs)


def focus():
    for aperture, focal, native, expected in [(107, 700, "6.5", "4.907"),
                                               (140, 980, "7", "5.250"),
                                               (152, 1200, "8", "5.921")]:
        work = D(focal) * D(".75")
        ratio = work / aperture
        require(f"{ratio:.3f}" == expected, aperture)
        print(f"{aperture} mm: {work} mm / {aperture} mm = f/{ratio:.5f}",
              "using rounded starting ratio:", D(native) * D(".75"))
    require((D("7.1") - 6) * D("25.4") == D("27.94"), "inches")
    require(D("19.38") * D(".45359237") == D("8.7906201306"), "pounds")
    require(D("75.30") - D("71.75") == D("3.55"), "adapters")
    samples = [line.strip("|").split("|") for line in REPORT.splitlines()
               if line.startswith(("|486|", "|546|", "|589|", "|656|"))]
    require([int(r[0]) for r in samples] == [486, 546, 589, 656], "wavelengths")
    for (w, individual, green, single, diff), expected in zip(
            samples, ["0.00", "0.00", "0.09", "0.57"], strict=True):
        require(D(individual) - D(green) == D(diff) == D(expected) and
                0 <= D(green) <= D(individual) <= D(single) <= 1, w)
    print("Four reported wavelength differences checked. No polychromatic estimate.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--file", nargs=2, metavar=("AP_KEY", "PATH"),
                        help="optionally compare a locally obtained file against its recorded digest")
    args = parser.parse_args()
    data = evidence()
    prices()
    focus()
    if args.file:
        key, path = args.file
        raw = Path(path).read_bytes()
        require(str(len(raw)) == data[key]["字节"] and
                sha256(raw).hexdigest() == data[key]["SHA256"], f"{key} version mismatch")
        print(key, "digest matches")
    print("PASS 27 sources, ten APM prices, four proposed tables and sample arithmetic.")


if __name__ == "__main__":
    main()
