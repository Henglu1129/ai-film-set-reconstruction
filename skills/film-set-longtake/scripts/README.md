# 脚本索引

## 可以直接改着用（scripts/）
| 文件 | 步骤 | 作用 |
|---|---|---|
| extract_frames.sh | 1 | 切镜头、去黑边、每 3 帧抽一张 SfM 图、接触印样 |
| detect_people.py | 2 | YOLOX-m（整帧 + 3 块瓦片）+ MediaPipe Pose → jsonl |
| draw_detections.py | 2 | 在原片帧上画检测框和骨骼，用来检查效果或做展示图 |
| vp_focal.py | 3a | LSD 线段 → 消失点 → 焦距 |
| sfm_pycolmap.py | 3b | pycolmap 重建模板（API 以安装的版本为准） |
| ground_fit.py | 3c | 用站着的人同时求地面和比例；里面带一个通用的 soft-L1 LM 求解器 `least_squares` |
| carpose.py | 3d | 已知机位下拟合静止车辆的位姿（车身角点投影对检测框） |
| fit_pose_manual.py | 3d | 手工像素特征 → 解相机 (x, y, z, yaw, pitch)，给 SfM 失效段做关键帧 |
| wire_check.py | 3e | 关键物体线框投影到原片帧上，快速检查机位对位 |
| tracklets.py | 5 | 图像空间的人物短轨迹（宁断不串） |
| dsj_rig.py | 5 | Rodin 人物网格自动绑骨架、蒙皮，MediaPipe 驱动姿态（在 Blender 里 import） |
| [blocking_audit.py](blocking_audit.py) | 5–6 | [逐帧名单与扫掠检查](../references/ensemble-blocking.md)，筛出人、器材和静态布景的候选冲突。支持 --self-test |
| longtake_geometry.py | 6 | 真实内参反投影四角，生成锥面拓扑，检查投影、镜筒和左右速度。可用 --self-test |
| blender_qa_render.py | 6 | 用原片机位按秒和精确反馈帧渲染（支持车内切换回调并恢复场景设置） |
| compare_pdf.py | 6 | 「原片｜渲染」审片 PDF，每页 8 组，可以附上本轮修改说明 |
| [longtake_delivery.py](longtake_delivery.py) | 8 | [四窗尺寸、定格时间表与卡片](../references/hidden-cut-layout.md)，生成时间映射用标准库，图像合成用 Pillow。支持 --self-test |
| blender_bg_render.py | 7 | 在用户开着的 Blender 里用 timer 后台逐帧渲染，可断点续渲，完成后写 _DONE |
| make_captions.py | 8 | 段落字幕卡（标题 + 剧情一句 + 镜头一句）+ times.json |
| compose_part.sh | 8 | 分段合成 1080×1488 成片（上：拍摄现场 / 中：原片 / 下：字幕条） |
| showcase_cards.py | 9 | 1080×1440 展示卡片的版式工具（card / paste / chip / footer） |

> 跨片复用请先读 [连续空间与走位](../references/continuity.md)。历史例子中的橙色线框、固定画幅和字幕版式不作默认值。

## 《大事件》原样代码（scripts/reference/，参数全部要换）
| 文件 | 作用 |
|---|---|
| gravity_align.py | 用竖直消失点求「上」方向，把 SfM 各子模型转正 |
| street_compass.py / yaw_series.py | 水平消失点做罗盘（mod 90），逐段算偏航修正 |
| seg_align_5dof.py | 每段 SfM → 世界的 5 自由度相似变换（拟合静止车辆检测框） |
| integrate_motion.py | 按时变的偏航和比例累加 SfM 位移（适合比例或朝向缓慢漂移的段） |
| cam_assemble_example.py | 全片 `cam(f)`：各段变换 + 手工关键帧 Catmull-Rom + 偏航俯仰偏移，组装成一个函数 |
| cars_world.py | 车辆检测框底边 → 地面位置 → 短轨迹 |
| id_sheets.py / labels_example.py | 身份表生成，以及人工身份标注的写法 |
| people_to_world.py | 人物检测 → 地面位置（含脚被切掉、室内地板、滑出墙体、姿态朝向） |
| entities_staging.py | 合并、平滑、补洞、去重、朝向规则，以及 drop / path / put / PAIRS 人工补位 |
| pieces_assemble.py | 组装 bake 片段：逐采样机位、吊臂底座、观察机位、车、人、剧组 |
| blender_build_example.py | 整个场景的 Blender 构建脚本（楼、立面材质、道具、吊臂、人物绑定与动作、车、灯光、渲染相机） |

## 《人类之子》车内长镜头原样代码（scripts/reference/children_of_men/，参数全部要换）
| 文件 | 作用 |
|---|---|
| camkeys.py | 摄影机关键帧（车坐标系：x 右、y 前、z 上，偏航 0 朝车头），按段落分组；车外段写在停车时的车坐标里 |
| make_traj.py | 车的世界轨迹：速度曲线、倒车、车外段变道；同时把车坐标机位转成世界机位，输出 traj json |
| gen_refs.py | GPT-image-2（MuleRouter）批量出参考图，Key 从环境变量 MR_KEY 读 |
| com_assets.py | Rodin 资产统一尺寸、朝向，放进资产集合 |
| com_build.py | 整个场景的 Blender 构建：剖开车 + 轨道云台装置 + 车顶剧组 + 操作舱 + 车手舱、人物绑骨和动作、摩托警车袭击者、跟车 TopCam、车外段换正常车和车外摄影师 |
| com_render.py | timer 逐帧渲染 TopCam，同时记录每帧说明标签锚点的屏幕坐标 |
| compose.py | 合成 1080×1440：标题、原片、拍摄现场、素材标签、右侧说明标签、小窗、字幕条、剪辑点定格（含静音混音） |
| splice_freeze.py | 局部返工：解码上一版成片，只替换标题条和定格帧再编码混音 |
| freeze_stills.py / frame_stills.py | 改样式时先出剪辑点定格静帧或任意帧静帧给用户确认 |

### 同机位脚本参数

在 Blender 中先把场景帧率与片段对应，设置 CHK_FilmCam 和去黑边后的画幅。给 `blender_qa_render.py` 的执行环境传入 `FILM_QA_DIR`（新建审片目录）。`FILM_QA_FIRST` 指定片段第 0 帧所在的场景帧，默认 scene.frame_start。`FILM_QA_EXTRA` 接收零基片段帧数组或 range，追加到定帧率逐秒样本。需要显式映射时，`FILM_QA_FRAMES` 替换默认取样表，先把片段对齐到连续的场景帧。用 `FILM_QA_SIZE=(宽, 高)` 设置有效画幅，`FILM_QA_HIDE` 指定教学物体名称前缀，`FILM_QA_PREPARE(f, cam)` 可切换车内外壳的 hide_render。沿用大事件车内场景时可指定 FILM_QA_CAR=("CAR_blue","CAR_blue_int")，其他场景按座舱轮廓自定。脚本结束后恢复原相机、帧、输出设置与隐藏状态。

`compare_pdf.py` 需要 FFmpeg、ffprobe 和 Pillow。使用已裁好且与机位逐帧同步的片段；T0 为第一帧的原片秒数，notes.json 按零基片段帧号标注。没有系统中文字体时设置 FILM_QA_FONT。长区间逐帧检查优先用同步视频，PDF 用于逐秒及选定反馈帧。
