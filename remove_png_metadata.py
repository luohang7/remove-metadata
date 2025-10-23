import sys
import time
import argparse
from pathlib import Path
from typing import Tuple, Iterable
from concurrent.futures import ProcessPoolExecutor, as_completed

try:
    from PIL import Image
except ImportError:
    print("未找到 Pillow 库。请先安装：pip install -r requirements.txt 或 pip install Pillow", file=sys.stderr)
    sys.exit(1)


def remove_png_metadata_from_file(image_path: Path, *, fast: bool = False) -> Tuple[bool, str]:
    """移除单个 PNG 文件的所有元数据，原地覆盖。

    返回 (success, message)
    """
    if not image_path.exists() or not image_path.is_file():
        return False, f"跳过（不存在/不是文件）：{image_path.name}"

    temp_path = image_path.with_suffix(".tmp.png")

    try:
        with Image.open(image_path) as img:
            # 通过不传入 pnginfo/exif/icc_profile 等，重新保存即可剥离 PNG 的 tEXt/iTXt/zTXt/eXIf 等元数据
            data = img
            # 确保像素被解码，避免某些懒加载影响保存
            data.load()

            # 保存为临时文件；optimize=True 体积更小但更慢。fast 模式下关闭 optimize 以加速
            if fast:
                data.save(temp_path, format="PNG")
            else:
                data.save(temp_path, format="PNG", optimize=True)

        # 用无元数据版本替换原文件
        temp_path.replace(image_path)
        return True, f"已处理：{image_path.name}"
    except Exception as exc:  # noqa: BLE001 - 明确捕获并反馈
        # 清理临时文件
        try:
            if temp_path.exists():
                temp_path.unlink()
        except Exception:
            pass
        return False, f"失败：{image_path.name} -> {exc}"


def _iter_pngs(dir_path: Path) -> Iterable[Path]:
    return (p for p in sorted(dir_path.glob("*.png")))


def main() -> int:
    parser = argparse.ArgumentParser(description="移除目录下 PNG 的所有元数据（原地覆盖）")
    parser.add_argument("directory", nargs="?", default=str(Path(__file__).resolve().parent), help="目标目录，默认脚本同级目录")
    parser.add_argument("--fast", action="store_true", help="更快但体积可能略大（关闭 optimize）")
    parser.add_argument("--workers", type=int, default=1, help="并行进程数（建议 2-4）。默认 1")
    args = parser.parse_args()

    target_dir = Path(args.directory).resolve()
    if not target_dir.exists() or not target_dir.is_dir():
        print(f"目标目录无效：{target_dir}", file=sys.stderr)
        return 2

    png_files = list(_iter_pngs(target_dir))
    total = len(png_files)
    if total == 0:
        print("未在目标目录找到 .png 文件。")
        return 0

    print(f"开始处理目录：{target_dir}")
    print(f"文件数：{total}，模式：{'FAST' if args.fast else 'NORMAL'}，并行：{args.workers}")

    start = time.time()
    success_count = 0
    fail_count = 0

    if args.workers <= 1:
        for idx, png in enumerate(png_files, 1):
            ok, msg = remove_png_metadata_from_file(png, fast=args.fast)
            if ok:
                success_count += 1
            else:
                fail_count += 1
            elapsed = time.time() - start
            print(f"[{idx}/{total}] {msg} | 已用时 {elapsed:.1f}s")
    else:
        # 进程池更适合 CPU 密集型 PNG 压缩
        with ProcessPoolExecutor(max_workers=args.workers) as pool:
            future_map = {pool.submit(remove_png_metadata_from_file, png, fast=args.fast): png for png in png_files}
            done_count = 0
            for fut in as_completed(future_map):
                ok, msg = fut.result()
                done_count += 1
                if ok:
                    success_count += 1
                else:
                    fail_count += 1
                elapsed = time.time() - start
                print(f"[{done_count}/{total}] {msg} | 已用时 {elapsed:.1f}s")

    elapsed = time.time() - start
    print(f"完成。成功 {success_count} 个，失败 {fail_count} 个。总用时 {elapsed:.1f}s")
    return 0 if fail_count == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())


