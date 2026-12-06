"""
Builds a SMALL dataset (10 plants, ~34 classes) from the full PlantVillage dataset.

Usage:
    python prepare_dataset.py --src path/to/PlantVillage --per_class 60
Result:
    dataset/        -> training images  (60 per class)
    sample_images/  -> 3 unseen images per class, for the live demo
"""
import argparse, os, random, re, shutil

PLANTS = {"apple": "Apple", "cherry": "Cherry", "corn": "Corn", "grape": "Grape",
          "peach": "Peach", "pepper": "Pepper", "potato": "Potato",
          "squash": "Squash", "strawberry": "Strawberry", "tomato": "Tomato"}
EXT = (".jpg", ".jpeg", ".png")

def clean_class(folder):
    low = folder.lower()
    for key, plant in PLANTS.items():
        if low.startswith(key):
            if "___" in folder:
                disease = folder.split("___")[-1]
            else:
                disease = folder[len(key):]
            disease = re.sub(r"[^A-Za-z0-9]+", "_", disease).strip("_")
            return f"{plant}___{disease}"
    return None

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True)
    ap.add_argument("--per_class", type=int, default=60)
    ap.add_argument("--samples", type=int, default=3)
    a = ap.parse_args()
    random.seed(42)
    for d in ("dataset", "sample_images"):
        shutil.rmtree(d, ignore_errors=True)

    found = 0
    for root, dirs, files in os.walk(a.src):
        imgs = [f for f in files if f.lower().endswith(EXT)]
        if not imgs:
            continue
        cls = clean_class(os.path.basename(root))
        if cls is None:
            continue
        random.shuffle(imgs)
        train = imgs[:a.per_class]
        test = imgs[a.per_class:a.per_class + a.samples]
        os.makedirs(f"dataset/{cls}", exist_ok=True)
        os.makedirs(f"sample_images/{cls}", exist_ok=True)
        for f in train: shutil.copy(os.path.join(root, f), f"dataset/{cls}/{f}")
        for f in test:  shutil.copy(os.path.join(root, f), f"sample_images/{cls}/{f}")
        print(f"{cls:55s} train={len(train)} sample={len(test)}")
        found += 1
    if found == 0:
        raise SystemExit("No matching plant folders found. Check --src points to the PlantVillage 'color' folder.")
    print(f"\nDone: {found} classes from {len(set(c.split('___')[0] for c in os.listdir('dataset')))} plants.")

if __name__ == "__main__":
    main()
