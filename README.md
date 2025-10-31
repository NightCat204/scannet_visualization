# ScanNetv2 可视化工具

基于VKitti可视化范式开发的ScanNetv2 RGB-D序列3D可视化工具。

## 快速开始

```bash
# 1. 激活 vis_scannet conda 环境（必需）
conda activate vis_scannet

# 2. 测试环境
python tests/test_setup.py

# 3. 运行可视化（推荐使用超轻量模式首先测试）
bash scripts/run_vis.sh --ultra-light scene0000_00

# 或使用其他预设模式
bash scripts/run_vis.sh --light scene0000_00        # 轻量预览
bash scripts/run_vis.sh --quick scene0000_00        # 快速预览（平衡）

# 或直接使用Python
python vis_scannet.py --sens_file ../ScanNetv2/scene0000_00/scene0000_00.sens
```

**性能提示**：如果您的PC性能有限，建议：
1. 首先尝试 `--ultra-light` 模式（最低压力，1-2秒加载）
2. 如果流畅，再升级到 `--light` 或 `--quick` 模式
3. 根据您PC的响应能力选择最舒适的模式

**重要提示**：本工具必须在 `vis_scannet` conda 环境中运行，确保所有依赖已正确安装在该环境中。

---

## 核心功能

- ✅ 解析ScanNet `.sens`压缩格式（RGB-D + 相机参数）
- ✅ 3D点云实时投影和渲染
- ✅ 相机轨迹和视锥体可视化
- ✅ 基于Viser的交互式Web界面
- ✅ 多级性能优化（帧采样、点云下采样）

---

## 项目结构

```
scannet_visualization/
├── vis_scannet.py              # 主可视化程序
├── README.md                   # 项目文档
├── requirements.txt            # Python依赖
├── environment.yml             # Conda环境配置
├── utils/                      # 工具模块
│   ├── __init__.py
│   └── scannet_sens_reader.py  # SENS文件解析器
├── config/                     # 配置模块
│   ├── __init__.py
│   └── scannet_config.py       # 配置管理
├── scripts/                    # 启动脚本
│   └── run_vis.sh              # 快速启动脚本
└── tests/                      # 测试脚本
    ├── test_setup.py           # 环境检查
    └── test_sens_header.py     # SENS格式测试
```

---

## 文件说明

### 核心程序
- `vis_scannet.py` - 主可视化程序（398行）
- `utils/scannet_sens_reader.py` - SENS文件解析器，支持version 4格式（210行）
- `config/scannet_config.py` - 配置管理

### 工具脚本
- `scripts/run_vis.sh` - 快速启动脚本，支持多种预设模式（270行）
- `tests/test_setup.py` - 环境检查和依赖测试（233行）

### 配置文件
- `requirements.txt` - pip依赖列表（numpy, opencv, viser等）
- `environment.yml` - conda环境配置（Python 3.10 + 核心依赖）

---

## 环境配置

### 方式1: 使用现有 vis_scannet 环境（推荐）

```bash
# 激活环境
conda activate vis_scannet

# 确保依赖已安装
pip install -r requirements.txt

# 验证环境
python tests/test_setup.py
```

### 方式2: 创建新的 conda 环境

```bash
# 从配置文件创建环境（自动命名为 vis_scannet）
conda env create -f environment.yml

# 或显式指定环境名称（使用环境配置文件中定义的名称）
conda env create -n vis_scannet -f environment.yml

# 激活环境
conda activate vis_scannet

# 验证安装
python tests/test_setup.py
```

### 环境检查输出示例

```
============================================================
  检查 Conda 环境
============================================================
✅ 当前在 conda 环境: vis_scannet

============================================================
  检查Python版本
============================================================
Python版本: 3.11.0
✅ Python版本符合要求

============================================================
  检查依赖包
============================================================
✅ NumPy           - 版本 2.2.6
✅ OpenCV          - 版本 4.12.0
✅ Viser           - 版本 0.2.23
✅ SciPy           - 版本 1.16.2
✅ Pillow          - 版本 11.3.0
```

**环境配置说明**：
- `environment.yml` 中定义的环境名称为 **`vis_scannet`**
- 创建时会自动使用此名称（无需额外指定）
- 所有脚本都期望在此环境中运行

---

## 文件路径配置

### 重要提示

本工具使用相对路径和绝对路径两种方式定位 SENS 文件。根据你的数据存储位置，需要修改以下文件中的路径配置。

### 配置文件位置

三个文件中包含可配置的路径参数：

1. **run_vis.sh** （第 13-21 行）
2. **vis_scannet.py** （命令行参数）
3. **test_setup.py** （第 115-127 行）

### 相对路径配置

**优点**：简单易用，适合数据与脚本同级目录结构  
**缺点**：数据和脚本必须保持相对位置关系

**示例**（数据在脚本上级目录）：
```bash
# 目录结构
VGGT_Test/
├── scannet_visualization/          # 脚本位置
│   ├── run_vis.sh
│   ├── vis_scannet.py
│   └── test_setup.py
└── ScanNetv2/                      # 数据位置
    ├── scene0000_00/
    ├── scene0001_00/
    └── ...
```

**配置方式**：

在 `run_vis.sh` 中修改第 21 行：
```bash
# 相对路径（相对于脚本所在目录）
SCANNET_BASE_DIR="../ScanNetv2"
```

通过命令行运行：
```bash
python vis_scannet.py --sens_file ../ScanNetv2/scene0000_00/scene0000_00.sens
```

### 绝对路径配置

**优点**：灵活，可将数据放在任意位置，不受脚本位置限制  
**缺点**：需要完整的系统路径，可移植性较差

**配置方式**：

在 `run_vis.sh` 中修改第 21 行：
```bash
# 绝对路径（完整的系统路径）
SCANNET_BASE_DIR="/home/<username>/data/ScanNetv2"
```

通过命令行运行：
```bash
python vis_scannet.py --sens_file /home/<username>/data/ScanNetv2/scene0000_00/scene0000_00.sens
```

在 `test_setup.py` 中修改第 127 行：
```python
# 改为你的绝对路径
relative_path = "/home/<username>/data/ScanNetv2/scene0000_00/scene0000_00.sens"
```

### 查找你的数据路径

```bash
# 查找 ScanNetv2 数据所在位置
find ~ -name "scene0000_00.sens" -type f

# 输出示例
# /home/user/data/ScanNetv2/scene0000_00/scene0000_00.sens

# 复制路径到配置文件中
```

### 路径配置常见错误

**错误 1：找不到文件**
```
ERROR - File not found: ../ScanNetv2/scene0000_00/scene0000_00.sens
```
**解决**：检查相对路径是否正确，或改用绝对路径

**错误 2：权限不足**
```
Permission denied: /data/ScanNetv2/...
```
**解决**：确保用户有读权限 `chmod +r` 或联系系统管理员

**错误 3：路径中文件名错误**
```
File not found: /data/scannet/scene0_00/scene0_00.sens
```
**解决**：确保文件名拼写正确（区分大小写）

---

## 使用方法

### 前提条件
- 确保已激活 `vis_scannet` conda 环境：`conda activate vis_scannet`
- 根据你的数据位置，修改脚本中的路径配置（见 [文件路径配置](#文件路径配置) 章节）

### 1. 基础可视化

使用相对路径：
```bash
python vis_scannet.py --sens_file ../ScanNetv2/scene0000_00/scene0000_00.sens
```

使用绝对路径：
```bash
python vis_scannet.py --sens_file /home/<username>/data/ScanNetv2/scene0000_00/scene0000_00.sens
```

### 2. 使用启动脚本（推荐）

修改 `scripts/run_vis.sh` 中的 `SCANNET_BASE_DIR`，然后运行：

#### 低压力预览模式（推荐首先尝试）

```bash
# 🌟 超轻量预览（最低压力，最快加载，~60K点）
bash scripts/run_vis.sh --ultra-light scene0000_00

# 轻量预览（低压力，快速加载，~228K点）
bash scripts/run_vis.sh --light scene0000_00

# 快速预览（平衡配置，中等加载时间，~1.02M点）
bash scripts/run_vis.sh --quick scene0000_00

# 标准轻量（增强预览，较长加载时间，~1.02M点）
bash scripts/run_vis.sh --balanced scene0000_00

# 选择性可视化（策略性低压，无视锥体，~285K点）
bash scripts/run_vis.sh --selective scene0000_00
```

#### 高质量与调试模式

```bash
# 完整可视化（所有帧，stride=2，高质量，高压力）
bash scripts/run_vis.sh full scene0000_00

# 调试模式（仅10帧，快速测试）
bash scripts/run_vis.sh debug scene0000_00

# 相机轨迹模式（稀疏点云+密集轨迹，stride=5）
bash scripts/run_vis.sh camera scene0000_00

# 查看所有选项
bash scripts/run_vis.sh --help
```

**完整预设模式对比**：

| 模式 | 最大帧数 | 帧步长 | 点云下采样 | 总点数 | 加载时间 | 用途 |
|------|---------|--------|-----------|--------|---------|------|
| `--ultra-light` | 50 | 10 | 5 | ~60K | 1-2s | ⭐ 快速测试（首选） |
| `--light` | 100 | 8 | 4 | ~228K | 3-5s | 场景概览 |
| `--quick` | 150 | 5 | 3 | ~1.02M | 8-12s | 平衡配置 |
| `--balanced` | 200 | 4 | 3 | ~1.02M | 15-20s | 增强预览 |
| `--selective` | 300 | 20 | 4 | ~285K | 4-6s | 轨迹追踪 |
| `full` | 无限制 | 2 | 2 | 大量 | 分钟级 | 完整可视化 |
| `debug` | 10 | 1 | 2 | 中等 | <5s | 调试测试 |
| `camera` | 无限制 | 5 | 8 | 中等 | 变长 | 轨迹查看 |
| 默认 | 100 | 8 | 4 | ~228K | 3-5s | 日常使用 |

### 3. 直接使用Python命令

如果不使用启动脚本，可直接运行Python命令。**注意：参数间不能有注释**。

#### 超轻量预览（首推）
```bash
python vis_scannet.py \
  --sens_file ../ScanNetv2/scene0000_00/scene0000_00.sens \
  --max_frames 50 \
  --frame_stride 10 \
  --depth_downsample 5 \
  --max_depth 6.0 \
  --point_size 0.003 \
  --no_frustum \
  --port 8085
```
**特点**: 60K点，1-2秒加载，极速响应，无相机视锥体

#### 轻量预览
```bash
python vis_scannet.py \
  --sens_file ../ScanNetv2/scene0000_00/scene0000_00.sens \
  --max_frames 100 \
  --frame_stride 8 \
  --depth_downsample 4 \
  --max_depth 7.0 \
  --point_size 0.004 \
  --no_frustum \
  --port 8085
```
**特点**: 228K点，3-5秒加载，流畅交互，无相机视锥体

#### 快速预览（平衡）
```bash
python vis_scannet.py \
  --sens_file ../ScanNetv2/scene0000_00/scene0000_00.sens \
  --max_frames 150 \
  --frame_stride 5 \
  --depth_downsample 3 \
  --max_depth 7.5 \
  --point_size 0.005 \
  --frustum_scale 0.2 \
  --port 8085
```
**特点**: 1.02M点，8-12秒加载，良好体验，显示缩小的相机视锥体

#### 标准轻量（增强）
```bash
python vis_scannet.py \
  --sens_file ../ScanNetv2/scene0000_00/scene0000_00.sens \
  --max_frames 200 \
  --frame_stride 4 \
  --depth_downsample 3 \
  --max_depth 8.0 \
  --point_size 0.005 \
  --frustum_scale 0.25 \
  --port 8085
```
**特点**: 1.02M点，15-20秒加载，高质量预览，显示中等相机视锥体

#### 选择性可视化
```bash
python vis_scannet.py \
  --sens_file ../ScanNetv2/scene0000_00/scene0000_00.sens \
  --max_frames 300 \
  --frame_stride 20 \
  --depth_downsample 4 \
  --max_depth 6.0 \
  --point_size 0.006 \
  --no_frustum \
  --port 8085
```
**特点**: 285K点，4-6秒加载，轻量感知，适合轨迹追踪，无相机视锥体

### 4. 自定义参数

```bash
python vis_scannet.py \
    --sens_file /absolute/or/relative/path/to/scene.sens \
    --max_frames 500 \
    --frame_stride 3 \
    --depth_downsample 2 \
    --max_depth 8.0 \
    --point_size 0.005 \
    --frustum_scale 0.3 \
    --port 8085
```

### 5. 访问可视化界面

程序启动后会显示：
```
╭──────────────── viser ────────────────╮
│             ╷                         │
│   HTTP      │ http://localhost:8085   │
│   Websocket │ ws://localhost:8085     │
│             ╵                         │
╰───────────────────────────────────────╯
(viser) Generated share URL: https://xxx.share.viser.studio
```

在浏览器中打开：
- **本地访问**: `http://localhost:8085`
- **远程访问**: 使用生成的 share URL（24小时有效）

---

## 参数说明与性能影响

### 必需参数
- `--sens_file` - ScanNet `.sens`文件路径（必需）

### 可视化参数
- `--point_size` - 点云点大小（默认: 0.005，范围: 0.001-0.02）
  - 较小值：点云更精细，渲染压力增加
  - 较大值：点云更粗糙，性能更好
- `--port` - Web服务器端口（默认: 8085）
- `--no_frustum` - 禁用相机视锥体显示（推荐用于低性能设备）
- `--frustum_scale` - 视锥体缩放比例（默认: 0.3，范围: 0.1-1.0）
  - 较小值：视锥体更小，几何复杂度低，性能更好
  - 较大值：视锥体更大，更容易看清相机视角

### 性能优化参数（影响度从大到小）

| 参数 | 范围 | 默认值 | 性能影响 | 优化建议 |
|------|------|--------|----------|---------|
| **--max_frames** | 1-8000 | None | ⭐⭐⭐⭐⭐ 极高 | 限制在50-300效果最佳 |
| **--frame_stride** | 1-100 | 1 | ⭐⭐⭐⭐ 很高 | 使用5-20能大幅降压 |
| **--depth_downsample** | 1-8 | 2 | ⭐⭐⭐⭐ 很高 | 使用3-5时性能最优 |
| **--no_frustum** | 是/否 | 否 | ⭐⭐⭐ 高 | 低端机器强烈推荐禁用 |
| **--max_depth** | 1-20(m) | 8.0 | ⭐⭐ 中 | 合理范围可过滤噪声 |
| **--point_size** | 0.001-0.02 | 0.005 | ⭐⭐ 中 | 主要影响视觉感受 |
| **--frustum_scale** | 0.1-1.0 | 0.3 | ⭐ 低 | 视觉优化，性能影响小 |

### 性能优化策略

**PC配置较低时的推荐顺序**：
1. 第一步：减少 `--max_frames`（收益最大，50-100帧）
2. 第二步：增加 `--frame_stride`（5-10帧采样）
3. 第三步：增加 `--depth_downsample`（3-5倍下采样）
4. 第四步：使用 `--no_frustum`（禁用相机视锥体）

**示例**：如果当前配置卡顿，依次尝试
```bash
bash scripts/run_vis.sh --ultra-light scene0000_00    # 最低压力
bash scripts/run_vis.sh --light scene0000_00          # 低压力
bash scripts/run_vis.sh --quick scene0000_00          # 平衡压力
bash scripts/run_vis.sh --balanced scene0000_00       # 较高压力
```

---

## 性能优化指南

本工具提供5种递进的低压力配置方案，从**超轻量**到**平衡**，满足不同PC配置的需求。

### 推荐使用流程

**第一步：快速诊断您PC的能力**
```bash
bash scripts/run_vis.sh --ultra-light scene0000_00
```
如果这个模式流畅（1-2秒加载，快速响应），说明系统运行正常。

**第二步：找到舒适的平衡点**

逐级升级直到找到最适配的模式：
```bash
# 如果ultra-light流畅，尝试升级
bash scripts/run_vis.sh --light scene0000_00
# 预期：3-5秒加载，流畅交互

# 如果light流畅，继续升级
bash scripts/run_vis.sh --quick scene0000_00
# 预期：8-12秒加载，良好体验

# 如果quick仍流畅，尝试
bash scripts/run_vis.sh --balanced scene0000_00
# 预期：15-20秒加载，高质量
```

**第三步：固定配置日常使用**

找到舒适的模式后，记下该模式名称，后续使用即可。

### 常见场景优化

#### 场景1: 内存不足（OOM）

使用以下策略（按优先级）：

```bash
# 策略1: 使用超轻量或轻量预览（最有效）
bash scripts/run_vis.sh --ultra-light scene_name

# 策略2: 手动限制帧数
python vis_scannet.py --sens_file xxx.sens --max_frames 50

# 策略3: 增加帧步长
python vis_scannet.py --sens_file xxx.sens --frame_stride 10

# 策略4: 增加点云下采样
python vis_scannet.py --sens_file xxx.sens --depth_downsample 6
```

#### 场景2: 加载速度慢

```bash
# 使用debug模式快速测试（仅10帧）
bash scripts/run_vis.sh debug scene_name

# 限制最大帧数（最有效）
python vis_scannet.py --sens_file xxx.sens --max_frames 100

# 使用ultra-light或light模式
bash scripts/run_vis.sh --ultra-light scene_name
```

#### 场景3: 点云过于稀疏

```bash
# 减小下采样因子（使用light或quick模式）
bash scripts/run_vis.sh --light scene_name

# 或手动调整
python vis_scannet.py --sens_file xxx.sens --depth_downsample 2

# 减小点大小使其更清晰
python vis_scannet.py --sens_file xxx.sens --point_size 0.003
```

#### 场景4: 浏览器渲染卡顿

```bash
# 禁用相机视锥体（减少几何复杂度）
bash scripts/run_vis.sh --ultra-light scene_name

# 或手动添加参数
python vis_scannet.py --sens_file xxx.sens --no_frustum

# 减少显示帧数
python vis_scannet.py --sens_file xxx.sens --max_frames 50 --frame_stride 10
```

### 性能基准

**PC能力评估**：

| 流畅指标 | 对应模式 |
|---------|---------|
| 加载时间 < 2秒，极速响应 | ✅ ultra-light 模式 |
| 加载时间 3-5秒，流畅交互 | ✅ light 模式 |
| 加载时间 8-12秒，良好体验 | ✅ quick 模式 |
| 加载时间 15-20秒，可接受 | ✅ balanced 模式 |
| 加载时间 > 30秒，显著卡顿 | ⚠️ 需要进一步优化 |

**卡顿信号**（如出现以下现象，建议降低配置）：
- 加载进度停滞或无响应
- 浏览器页面无反应
- 点云出现后持续卡顿
- 旋转/缩放有延迟

---

## 常见问题

### Q0: 我的PC很慢，应该用什么模式？
**A:** 按以下顺序尝试：
```bash
# 首先尝试最轻量的模式
bash scripts/run_vis.sh --ultra-light scene0000_00

# 如果流畅，升级到
bash scripts/run_vis.sh --light scene0000_00

# 如果仍流畅，继续升级
bash scripts/run_vis.sh --quick scene0000_00
```
找到流畅的模式后，后续就使用该模式。

### Q1: 提示 "当前未在 conda 环境 vis_scannet 中运行"
**A:** 运行前需要激活环境：
```bash
conda activate vis_scannet
python tests/test_setup.py
```

### Q2: ModuleNotFoundError: No module named 'viser'
**A:** 依赖未安装或安装在错误的环境中：
```bash
conda activate vis_scannet
pip install -r requirements.txt
```

### Q3: 内存不足 (MemoryError)
**A:** 使用低压力配置方案：
```bash
# 推荐使用预设的优化模式
bash scripts/run_vis.sh --ultra-light scene_name

# 或手动限制
python vis_scannet.py --sens_file xxx.sens --max_frames 50 --depth_downsample 5
```

### Q4: 浏览器无法连接到可视化界面
**A:** 检查端口占用或更换端口：
```bash
# 检查端口
lsof -i :8085

# 使用其他端口
bash scripts/run_vis.sh --ultra-light scene0000_00 --port 8090
# 或
python vis_scannet.py --sens_file xxx.sens --port 8090
```

### Q5: SENS 文件读取失败 (zlib.error)
**A:** 检查：
- 文件路径是否正确
- 文件是否完整（未损坏）
- 是否为 ScanNet v2 格式（version 4）

### Q6: 点云显示异常或缺失
**A:** 可能的原因：
- 深度图解压失败 → 检查日志中的警告信息
- 深度值超出范围 → 调整 `--max_depth` 参数
- 相机内参错误 → 使用 `test_sens_header.py` 验证文件格式

### Q7: 找不到 ScanNet 数据文件
**A:** 确保数据目录结构正确：
```
VGGT_Test/
├── scannet_visualization/    # 工具目录（当前位置）
└── ScanNetv2/                # 数据目录
    └── scene0000_00/
        └── scene0000_00.sens
```

### Q8: 命令行提示"参数未找到"错误
**A:** Bash命令中不能在参数间写注释。应避免以下写法：
```bash
# ❌ 错误：包含注释
python vis_scannet.py \
  --max_frames 50 \          # 最大加载帧数
  --frame_stride 10          # 帧采样步长
```
应改为：
```bash
# ✅ 正确：无注释
python vis_scannet.py \
  --max_frames 50 \
  --frame_stride 10 \
  --port 8085
```
或使用启动脚本，注释写在脚本外：
```bash
bash scripts/run_vis.sh --ultra-light scene0000_00
```

---

## 依赖要求

### 核心依赖
- Python ≥ 3.8
- numpy ≥ 1.24.0
- opencv-python ≥ 4.8.0
- viser ≥ 0.2.23
- scipy ≥ 1.11.0
- Pillow ≥ 10.0.0

### 可选依赖（CUDA加速）
- cupy-cuda11x ≥ 12.0.0
- numba ≥ 0.58.0

---

## 技术架构

### SENS 文件格式（Version 4）

**文件头部结构**：
```
version (uint32, 4 bytes)
strlen (uint64, 8 bytes)
sensor_name (char[strlen])
intrinsic_color (float[16], 64 bytes, 4x4 matrix)
extrinsic_color (float[16], 64 bytes, 4x4 matrix)
intrinsic_depth (float[16], 64 bytes, 4x4 matrix)
extrinsic_depth (float[16], 64 bytes, 4x4 matrix)
color_compression_type (int32, 4 bytes)
depth_compression_type (int32, 4 bytes)
color_width (uint32, 4 bytes)
color_height (uint32, 4 bytes)
depth_width (uint32, 4 bytes)
depth_height (uint32, 4 bytes)
depth_shift (float, 4 bytes)
num_frames (uint64, 8 bytes)
```

**每帧数据结构**：
```
camera_to_world (float[16], 64 bytes, 4x4 matrix)
timestamp_color (uint64, 8 bytes)
timestamp_depth (uint64, 8 bytes)
color_size_bytes (uint64, 8 bytes)
depth_size_bytes (uint64, 8 bytes)
color_data (bytes[color_size_bytes], JPEG compressed)
depth_data (bytes[depth_size_bytes], zlib compressed uint16)
```

**关键特性**：
- 颜色图像：JPEG 压缩，直接解码（无需 zlib）
- 深度图像：zlib 压缩的 uint16 数组，单位为毫米
- 深度转换：`depth_meters = depth_uint16 / 1000.0`

### 数据流程

```
SENS 文件读取
  ↓
[scannet_sens_reader.py]
  ├─ 解析头部 → 相机内参、分辨率、帧数
  ├─ 读取帧数据 → RGB + Depth + Pose
  ├─ JPEG 解码 → RGB 图像 (H×W×3)
  └─ zlib 解压 → 深度图 (H×W)
  ↓
[vis_scannet.py]
  ├─ 深度反投影 → 3D 点坐标（相机坐标系）
  ├─ 位姿变换 → 世界坐标系点云
  ├─ 下采样优化 → 减少点数
  └─ RGB 采样 → 点云颜色
  ↓
[Viser 渲染]
  ├─ 点云可视化 (WebGL)
  ├─ 相机轨迹显示
  ├─ 视锥体渲染
  └─ 交互式控制
  ↓
浏览器 3D 交互界面
```

### 与VKitti对比

| 特性 | VKitti | ScanNetv2 |
|------|--------|-----------|
| **数据格式** | txt + png | .sens (二进制压缩) |
| **压缩方式** | 无 | JPEG (RGB) + zlib (Depth) |
| **深度单位** | 米 (float) | 毫米 (uint16) |
| **序列长度** | ~300帧 | 3000-8000帧 |
| **分辨率** | 1242×375 | 1296×968 (RGB), 640×480 (D) |
| **文件大小** | ~500MB | ~3-5GB |
| **加载速度** | 快 | 慢（需解压） |
| **内存需求** | 低 | 高（需优化） |
| **室内/室外** | 室外（虚拟） | 室内（真实） |

**设计差异**：
- VKitti 数据简单直接，适合快速可视化
- ScanNetv2 数据密集压缩，需专门的解析器和优化策略

---

## 集成到VGGT项目

### 当前集成状态

本工具位于 `VGGT_Test/scannet_visualization/`，作为独立模块使用。

**目录结构**：
```
VGGT_Test/
├── vggt/                      # VGGT 主项目
│   └── training/
│       └── visualization/     # VKitti 等数据集可视化
├── scannet_visualization/     # ScanNetv2 专用工具（本工具）
└── ScanNetv2/                # ScanNet 数据目录
```

### 使用方式

由于 ScanNetv2 数据量大、格式特殊，推荐作为独立工具使用：

```bash
cd VGGT_Test/scannet_visualization
conda activate vis_scannet
bash scripts/run_vis.sh quick scene0000_00
```

### 与 vis_dataset.py 的关系

VGGT 的 `training/visualization/vis_dataset.py` 支持多种数据集可视化，但 ScanNetv2 由于以下原因使用独立工具：

1. **数据格式复杂**：`.sens` 二进制格式需要专门的解析器
2. **内存占用大**：单场景可达 5000+ 帧，需要特殊优化
3. **功能专门化**：需要点云下采样、帧采样等 ScanNet 特有的优化

如需在 `vis_dataset.py` 中添加 ScanNet 支持，建议简单调用本工具：

```python
# 在 training/visualization/vis_dataset.py 中添加
elif args.dataset == "scannetv2":
    print("  bash scripts/run_vis.sh quick <scene_name>")
    print("  cd ../../scannet_visualization")
    print("  bash run_vis.sh quick <scene_name>")
    sys.exit(0)
```

---

## 扩展开发

### 调试工具

本工具提供了 `test_sens_header.py` 用于调试 SENS 文件格式：

```bash
python test_sens_header.py ../ScanNetv2/scene0000_00/scene0000_00.sens
```

输出包括：
- 文件头部各字段的原始字节和解析结果
- 分辨率、帧数等关键参数的合理性检查
- 有助于排查文件格式问题

### CUDA 加速（规划中）

当前点云投影使用 NumPy，可用 CuPy 加速：

```python
# 安装 CUDA 支持
pip install cupy-cuda11x  # 根据 CUDA 版本调整

# 在 vis_scannet.py 中实现
def project_depth_to_world_cuda(depth, intrinsics, pose):
    import cupy as cp
    # GPU 加速的点云投影
    # 预期提速 5-10x
    pass
```

### 语义分割可视化

ScanNetv2 提供语义标签（需单独下载），可扩展显示：

```python
# 读取语义标签文件
def load_semantic_labels(scene_dir):
    # 读取 .segs.json 和 .aggregation.json
    pass

# 使用标签着色点云
colors = label_to_color(semantic_labels, colormap='scannet')
server.scene.add_point_cloud(colors=colors)
```

### 多场景对比

批量加载多个场景进行对比：

```python
# 规划：支持多场景同时可视化
python vis_scannet.py \
    --sens_files scene1.sens scene2.sens \
    --layout side_by_side
```

---

## 相关资源

- **ScanNet官网**: http://www.scan-net.org/
- **ScanNet GitHub**: https://github.com/ScanNet/ScanNet
- **Viser文档**: https://viser.studio/
- **VGGT项目**: ../vggt/

---

**版本**: v1.1
**最后更新**: 2025-10-31  
**作者**: Pengyuan Wang 
**测试环境**: Python 3.11 + Ubuntu 24.04 + conda vis_scannet

**已知限制**：
- 不支持 SENS version < 4
- 大场景（>5000 帧）需要手动优化参数
- 点云投影暂未使用 GPU 加速

**后续计划**：
- [ ] CUDA 加速点云投影
- [ ] 语义分割可视化
- [ ] 多场景对比模式
- [ ] 视频导出功能
