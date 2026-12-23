"""Seedream 图片生成的公共部分。

所有出图脚本都通过这里调用 Seedream，这样下载、记账、跳过已有文件、
试跑（--dry-run）只写一遍。

底层用的是本机另一个项目里的 `dh_common` 模块（通过 Monid 命令行调用
Seedream、下载图片、记录花费）。它不在本仓库，位置用环境变量
DH_COMMON_DIR 指定。密钥由 Monid 自己管理，这里不接触。
"""
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
CHARACTERS_DIR = REPO_ROOT / "characters"

# 文生图：用来出新面孔的候选图，每张约 $0.09
TEXT_TO_IMAGE = "/v1/image/seedream-5.0-pro"
# 参考图生图：用来出定妆照，能保持同一张脸，每张约 $0.095
IMAGE_TO_IMAGE = "/v1/image/seedream-5.5"

PORTRAIT_9_16 = "1600x2848"   # 候选图，竖屏
PORTRAIT_3_4 = "1920x2560"    # 脸部定妆照
LANDSCAPE_16_9 = "3840x2160"  # 全身三视图

_dh_common = None


def _load_dh_common():
    """第一次真正出图时才加载 dh_common，这样试跑不需要它。"""
    global _dh_common
    if _dh_common is None:
        sys.path.insert(0, os.environ.get("DH_COMMON_DIR", "F:/trans/digital-human/scripts"))
        import dh_common
        _dh_common = dh_common
    return _dh_common


def upload_reference(image_path, storage_key):
    """把本地参考图传到临时存储，返回 Seedream 能读取的链接。"""
    return _load_dh_common().sfs_public_url(Path(image_path), storage_key)


def generate(label, endpoint, prompt, size, dest, reference_images=None, dry_run=False):
    """生成一张图并保存到 dest。

    label            这次生成在花费记录里的名字
    reference_images 参考图链接列表（只有定妆照需要）
    dry_run          只打印提示词，不调用接口、不花钱

    dest 已存在时直接跳过，所以脚本可以反复运行，只补缺的图。
    """
    dest = Path(dest)
    if dest.exists():
        print(f"已存在，跳过：{dest.name}")
        return
    if dry_run:
        print(f"\n===== {label}  ({size}) → {dest}\n{prompt}")
        return

    dh = _load_dh_common()
    # 运行记录和花费账单放在图片旁边
    dh.OUT, dh.RUNS, dh.BILL = dest.parent, dest.parent / "runs", dest.parent / "bill.md"

    payload = {"prompt": prompt, "size": size, "output_format": "jpeg", "watermark": False}
    if reference_images:
        payload["image"] = reference_images

    result = dh.monid_run(label, "bytedance", endpoint, payload, wait=120)
    url = result["output"]["data"][0]["url"]
    dh.download(url, dest)

    # 旁边留一个同名 json，记下这张图的来源，方便以后追查
    source_info = {"runId": result["runId"], "original_url": url, "expires": dh.url_expiry(url)}
    dest.with_suffix(".json").write_text(json.dumps(source_info, indent=1), encoding="utf-8")
    print(f"完成：{dest.name}")


def run_in_parallel(jobs, workers=4):
    """同时跑多个出图任务。jobs 是一组不带参数的函数。"""
    with ThreadPoolExecutor(workers) as pool:
        list(pool.map(lambda job: job(), jobs))
