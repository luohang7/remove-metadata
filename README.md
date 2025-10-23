## PNG 元数据移除工具（Python）

一个用于批量移除 PNG 图片所有元数据（如 tEXt/iTXt/zTXt/eXIf 等）的轻量脚本。默认处理脚本同级目录下的 `.png` 文件，可选指定目录；支持快速模式与多进程加速，原地覆盖保存，不改变像素与画质。

### 安装

```bash
pip install -r requirements.txt
```

### 使用

```bash
# 在脚本同级目录处理所有 PNG
python remove_png_metadata.py

# 指定目录
python remove_png_metadata.py "C:\\path\\to\\dir"

# 快速模式（关闭优化，速度更快，体积略大）
python remove_png_metadata.py --fast

# 多进程并行（建议 2~4）
python remove_png_metadata.py --workers 4

# 组合示例：指定目录 + 快速模式 + 并行
python remove_png_metadata.py "C:\\path\\to\\dir" --fast --workers 4
```

### 参数

- `directory`（可选）：要处理的目录，默认脚本所在目录。
- `--fast`：快速模式，关闭 `optimize=True`，处理更快但文件体积可能略大（常见 1%–10%）。
- `--workers N`：并行进程数（对 normal 和 fast 都有效）。建议 2–4；Windows 下过高并发不一定更快。

### 运行效果

脚本会输出进度，例如：

```text
[12/300] 已处理：example.png | 已用时 23.4s
```

完成后会统计成功/失败数量与总耗时。

### 说明

- 本脚本使用 Pillow 重新保存 PNG 文件以剥离全部元数据（不传入 pnginfo/icc/exif）。
- 不会改变像素与画质，只删除元数据；会原地覆盖源文件。
- 若遇到“文件被占用/权限不足”，请关闭相关程序后重试。

### 许可

本项目采用 MIT 许可协议，详见 `LICENSE` 文件。


