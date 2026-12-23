"""第一步：出一批候选面孔，供挑选。

  python make_candidates.py kpop            # 韩系男女各两个
  python make_candidates.py west            # 三十岁左右的欧美女性三个
  python make_candidates.py kpop --dry-run  # 只看提示词，不花钱

图片存到 output/candidates/<批次>/。每张约 $0.09。
外貌描述在 cast.py 里改。
"""
import argparse

import seedream
from cast import CANDIDATE_SETS


def main():
    parser = argparse.ArgumentParser(description="用 Seedream 出一批候选面孔")
    parser.add_argument("batch", choices=CANDIDATE_SETS, help="候选批次")
    parser.add_argument("--dry-run", action="store_true", help="只打印提示词，不生成")
    args = parser.parse_args()

    batch = CANDIDATE_SETS[args.batch]
    out_dir = seedream.REPO_ROOT / "output" / "candidates" / args.batch
    if not args.dry_run:
        out_dir.mkdir(parents=True, exist_ok=True)

    def job_for(candidate_id, look):
        return lambda: seedream.generate(
            label=f"{batch.label_prefix}-{candidate_id}-seedream-5.0-pro",
            endpoint=seedream.TEXT_TO_IMAGE,
            prompt=batch.intro + look + batch.style,
            size=seedream.PORTRAIT_9_16,
            dest=out_dir / f"{candidate_id}.jpg",
            dry_run=args.dry_run,
        )

    seedream.run_in_parallel([job_for(cid, look) for cid, look in batch.looks.items()])


if __name__ == "__main__":
    main()
