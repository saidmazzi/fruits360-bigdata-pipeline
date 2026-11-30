"""Échantillon reproductible : N_CLASSES classes, N_PER_CLASS images max par classe."""
import os, random, shutil

SRC = "/content/data/fruits/fruits-360_100x100/fruits-360/Training"
DST = "/content/data/sample"
N_CLASSES, N_PER_CLASS, SEED = 25, 200, 42

def main():
    random.seed(SEED)
    classes = sorted(d for d in os.listdir(SRC) if os.path.isdir(os.path.join(SRC, d)))
    chosen = random.sample(classes, N_CLASSES)
    for c in chosen:
        imgs = [f for f in os.listdir(os.path.join(SRC, c)) if f.lower().endswith(".jpg")]
        os.makedirs(os.path.join(DST, c), exist_ok=True)
        for f in random.sample(imgs, min(N_PER_CLASS, len(imgs))):
            shutil.copy(os.path.join(SRC, c, f), os.path.join(DST, c, f))
    print(f"{len(chosen)} classes copiées dans {DST}")

if __name__ == "__main__":
    main()
