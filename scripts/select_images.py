"""Chọn K ảnh từ kho bằng hai cách (baseline và proposed) rồi ghi kết quả vào evidence/.

    baseline : chọn ngẫu nhiên K ảnh (seed cố định).
    proposed : embedding ResNet-50 -> chuẩn hóa L2 -> KMeans(K cụm) -> mỗi cụm lấy ảnh gần tâm nhất.

Code chỉ đọc ảnh và danh sách sample_id của kho. KHÔNG dùng nhãn, group_id hay scene_id.

Chạy lại:  python scripts/select_images.py
Đầu ra:
    evidence/selected.csv          verified để trống, scene_id=unknown -> người chấm điền sau
    evidence/pairs.csv             các cặp theo pair_review_rule, near_duplicate để trống
    evidence/proposed_clusters.csv cụm của từng ảnh trong kho (minh chứng cho cách proposed)
"""

import csv
import json
import random
from pathlib import Path

import numpy as np
import torch
from PIL import Image
from sklearn.cluster import KMeans
from torchvision import models

ROOT = Path(__file__).resolve().parent.parent
IMAGE_DIR = ROOT / "images" / "train"
MANIFEST = ROOT / "data_manifest.csv"
EVIDENCE = ROOT / "evidence"
CACHE = ROOT / "cache" / "embeddings_resnet50.npz"

cfg = json.loads((ROOT / "submission.json").read_text(encoding="utf-8"))["protocol"]
K = cfg["k"]
SEED_BASELINE = cfg["baseline"]["seed"]
SEED_PROPOSED = cfg["proposed"]["seed"]

# Các cặp hạng cần kiểm, giống hệt nhau cho cả hai cách (xem pair_review_rule).
PAIR_RANKS = [(3, 13), (4, 12), (5, 9), (6, 7), (6, 8)]


def load_pool():
    """Ảnh hợp lệ trong kho: role=pool, rights_status=allowed và có file trên đĩa."""
    ids = []
    with MANIFEST.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            if row["role"] != "pool" or row["rights_status"] != "allowed":
                continue
            path = IMAGE_DIR / f"{row['sample_id']}.jpg"
            if not path.exists():
                raise FileNotFoundError(f"Manifest có {row['sample_id']} nhưng thiếu file {path}")
            ids.append(row["sample_id"])
    ids.sort()  # thứ tự cố định để chạy lại ra cùng kết quả
    if len(ids) < 5 * K:
        print(f"Cảnh báo: kho chỉ có {len(ids)} ảnh, quá ít so với K={K} để chia cụm có ý nghĩa.")
    return ids


def select_baseline(ids):
    return random.Random(SEED_BASELINE).sample(ids, K)


def embed(ids):
    """Embedding ResNet-50 (ImageNet), lưu cache để lần sau chạy nhanh."""
    if CACHE.exists():
        data = np.load(CACHE, allow_pickle=False)
        if list(data["ids"]) == ids:
            return data["X"]

    weights = models.ResNet50_Weights.IMAGENET1K_V2
    net = models.resnet50(weights=weights)
    net.fc = torch.nn.Identity()  # bỏ lớp phân loại, lấy vector 2048 chiều
    net.eval()
    prep = weights.transforms()

    vecs = []
    with torch.no_grad():
        for i in range(0, len(ids), 16):
            batch = [prep(Image.open(IMAGE_DIR / f"{s}.jpg").convert("RGB")) for s in ids[i:i + 16]]
            vecs.append(net(torch.stack(batch)).numpy())
            print(f"  embedding {min(i + 16, len(ids))}/{len(ids)}", end="\r")
    print()
    X = np.concatenate(vecs)

    CACHE.parent.mkdir(exist_ok=True)
    np.savez(CACHE, ids=np.array(ids), X=X)
    return X


def select_proposed(ids):
    X = embed(ids)
    X = X / np.linalg.norm(X, axis=1, keepdims=True)

    km = KMeans(n_clusters=K, random_state=SEED_PROPOSED, n_init=10).fit(X)
    dist_to_center = np.linalg.norm(X - km.cluster_centers_[km.labels_], axis=1)

    picks = []
    for c in range(K):
        members = np.where(km.labels_ == c)[0]
        best = members[dist_to_center[members].argmin()]
        picks.append({"cluster": c, "size": len(members), "sample_id": ids[best]})

    # Hạng: cụm đông nhất -> rank 1; hòa thì theo sample_id.
    picks.sort(key=lambda p: (-p["size"], p["sample_id"]))

    rank_of_cluster = {p["cluster"]: r for r, p in enumerate(picks, 1)}
    chosen = {p["sample_id"] for p in picks}
    clusters = [
        {
            "sample_id": s,
            "cluster_rank": rank_of_cluster[km.labels_[i]],
            "cluster_size": int((km.labels_ == km.labels_[i]).sum()),
            "distance_to_center": f"{dist_to_center[i]:.4f}",
            "selected": "true" if s in chosen else "false",
        }
        for i, s in enumerate(ids)
    ]
    clusters.sort(key=lambda r: (r["cluster_rank"], float(r["distance_to_center"])))
    return [p["sample_id"] for p in picks], clusters


def write_csv(path, header, rows):
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


def main():
    ids = load_pool()
    print(f"Kho: {len(ids)} ảnh, K={K}")

    selections = {"baseline": select_baseline(ids)}
    selections["proposed"], clusters = select_proposed(ids)

    selected_rows, pair_rows = [], []
    for method, chosen in selections.items():
        assert len(chosen) == K and len(set(chosen)) == K
        for rank, sid in enumerate(chosen, 1):
            # verified để trống: chưa chấm. Người chấm điền true/false sau khi xem ảnh.
            selected_rows.append([method, rank, sid, "", "README.md", "unknown"])
        for a, b in PAIR_RANKS:
            pair_rows.append([method, chosen[a - 1], chosen[b - 1], "", "README.md"])

    write_csv(EVIDENCE / "selected.csv",
              ["method", "rank", "sample_id", "verified", "reference", "scene_id"], selected_rows)
    write_csv(EVIDENCE / "pairs.csv",
              ["method", "left_id", "right_id", "near_duplicate", "reference"], pair_rows)
    write_csv(EVIDENCE / "proposed_clusters.csv",
              ["sample_id", "cluster_rank", "cluster_size", "distance_to_center", "selected"],
              [list(r.values()) for r in clusters])

    overlap = set(selections["baseline"]) & set(selections["proposed"])
    for method, chosen in selections.items():
        print(f"\n{method}:")
        for rank, sid in enumerate(chosen, 1):
            print(f"  {rank:2d}. {sid}")
    print(f"\nẢnh trùng giữa hai cách: {len(overlap)} {sorted(overlap) if overlap else ''}")
    print("Đã ghi evidence/selected.csv, evidence/pairs.csv, evidence/proposed_clusters.csv")


if __name__ == "__main__":
    main()
