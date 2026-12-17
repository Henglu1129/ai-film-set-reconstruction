# 现场检查工具

在本技能根目录执行下列示例，或将脚本路径替换为技能的绝对路径。命令中的路径和编号都是示例。以实际帧率、文件名、工程帧和授权目录为准。工作位置受约束时一并设置临时目录。工具不会联网，代理应自行检查依赖并运行。避免把素材上传到外部服务。

## 参照帧与局部巡检

使用有 Pillow 的 Python 3.10+ 和支持 `-fps_mode` 的 FFmpeg、ffprobe。输入可以是用户指定原片或待验收的成片，输出目录须尚不存在。只解码第一条视频流。编号从零开始，按解码显示顺序。跨长片大量取帧时按场次分批，代理片要保存回原始时间轴的映射。

~~~sh
python3 scripts/viewproof.py film.mp4 review/entry --frames 12 48 112 --save-frames
python3 scripts/viewproof.py square.mp4 review/roof --span 0 143 6 --crop 0 0 3840 600 --width 480
python3 scripts/viewproof.py square.mp4 review/cross --span 47 65 1 --cols 4
~~~

- `--span` 是首帧、含尾上界、步长。末帧不在步长上时需另取。单次最多 120 张。裁切为显示方向下的左、上、宽、高像素，仅影响检查表。输出 `sheet.jpg`、`frames.csv`，加 `--save-frames` 保留未裁的全幅 PNG，位深随解码而定。
- CSV 记录 FFmpeg 滤镜帧时间，可能与剪辑工程、片头时间码和原文件非零起点有偏移。可变帧率不要用帧号除以标称帧率。多角度原片注意不同发行版、镜像和黑边。先把非方形像素或 HDR 代理按项目正确转换。检查表只判断布局、连续性和遮挡。颜色以同一色彩管理链上的母版为准。
- 工具会临时在新目录写取样帧，按输入分辨率预留空间。失败可能留下检查用文件，换新目录重试，不要覆盖旧项目。

## Blender 锚点投影

适用受信任的 Blender 透视相机工程，输入是已知或待验证的世界点与原片可见位置。选择静止、坚硬、可定位的交点，留出一个角度或部分锚点只做检验。单独指定项目帧与原片帧的对应。示例 CSV 的数值仅演示格式。

~~~csv
frame,id,x,y,z,u,v,set,camera
101,left_sill,-1.8,2.6,0.9,286,612,fit,Street
101,far_corner,2.1,13.0,3.2,1320,384,holdout,Street
~~~

~~~sh
blender --background scene.blend --python-exit-code 1 -P scripts/project_anchors.py -- points.csv residuals.csv --size 1920 1080
~~~

- frame 是 Blender 工程帧，xyz 是统一世界坐标，uv 是原片有效画幅左上为原点、向右向下的连续像素坐标。set 与 camera 可省略。填写相机名时必须与该帧的活动相机一致。验证文件不可已存在。
- 使用同一畸变校正和画幅比例，禁用渲染边界。输出 dx、dy 为投影减去实测，正号向右、向下。按帧与点集分开看中位、最大偏差和未投进画框的点。不要忽略 behind、outside、clipped。检查高残差是否集中在特定楼层或深度。先用拟合点校相机，再看留验点，避免拿留验集反复调参。
- 仅检查几何投影，不自动识别点、求相机、检查遮挡、模拟透镜畸变或合成器移位。世界点需按实际求值位置提供。镜面反射、透明折射和形变道具另测。脚本不保存场景。

## 编号帧审计

用 Python 3 标准库，只读目录。针对无交错 RGB/RGBA、8 或 16 位 PNG。例为 000.png 至 143.png，若文件名为 shot_0001.png 则改用 `--prefix shot_ --digits 4 --range 1 144`。

~~~sh
python3 scripts/frame_audit.py frames --range 0 143 --digits 3 --size 3840 2160 --depth 16
~~~

输出 JSON。核对 `valid`、`expected` 和 `formats`，其中颜色类型 2 为 RGB，6 为 RGBA。`recheck` 是缺失或损坏的编号，`duplicate_candidates` 是与前帧滤波后扫描数据相同的候选，仍需看画面。格式混用、损坏或缺号时返回 1。跳过临时文件。检查 PNG 块校验、压缩流与数据长度，不能替代完整解码或检查内容正确性。先确认没有并发写入，版本与模拟状态一致，再用实际渲染流程补齐缺口。
