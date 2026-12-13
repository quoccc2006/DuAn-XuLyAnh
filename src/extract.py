"""
extract.py - Trich xuat du lieu tu LOL-v2.zip:
  data/Low        : 100 anh test (Input)
  data/High       : 100 anh test (GT)  - chi de minh hoa
  data/Train/Low  : 689 anh train      - dung de toi uu tham so (khong ro ri)
  data/Train/High : 689 anh train GT   - chi de minh hoa
"""
import os
import zipfile

ZIP = r"C:\Users\Admin\Downloads\LOL-v2.zip"
ROOT = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(ROOT, "data")

TARGETS = {
    "LOL-v2/Real_captured/Test/Low/": os.path.join(DATA, "Low"),
    "LOL-v2/Real_captured/Test/Normal/": os.path.join(DATA, "High"),
    "LOL-v2/Real_captured/Train/Low/": os.path.join(DATA, "Train", "Low"),
    "LOL-v2/Real_captured/Train/Normal/": os.path.join(DATA, "Train", "High"),
}


def main():
    for d in TARGETS.values():
        os.makedirs(d, exist_ok=True)
    z = zipfile.ZipFile(ZIP)
    counts = {k: 0 for k in TARGETS}
    for name in z.namelist():
        if not name.endswith(".png"):
            continue
        for pref, outdir in TARGETS.items():
            if name.startswith(pref):
                dst = os.path.join(outdir, os.path.basename(name))
                if not os.path.exists(dst):
                    with z.open(name) as src, open(dst, "wb") as f:
                        f.write(src.read())
                counts[pref] += 1
                break
    for k, v in counts.items():
        print(f"{v:5d}  -> {TARGETS[k]}")


if __name__ == "__main__":
    main()
