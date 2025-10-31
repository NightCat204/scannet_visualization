#!/bin/bash

# ScanNetv2 快速可视化启动脚本
# 使用方法: ./run_vis.sh [scene_name] [options]

set -e

# 切换到脚本所在目录的父目录（项目根目录）
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
PROJECT_ROOT="$( cd "$SCRIPT_DIR/.." && pwd )"
cd "$PROJECT_ROOT"

# ============================================================================
# 配置项：请根据实际情况修改以下路径
# ============================================================================
# 相对路径示例（相对于项目根目录）：
#   SCANNET_BASE_DIR="../ScanNetv2"
# 绝对路径示例：
#   SCANNET_BASE_DIR="/home/<username>/data/ScanNetv2"
# ============================================================================
SCANNET_BASE_DIR="../ScanNetv2"
DEFAULT_SCENE="scene0000_00"
PORT=8085

# 颜色输出
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 打印带颜色的消息
print_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# 显示使用帮助
show_help() {
    cat << EOF
ScanNetv2 可视化工具 - 快速启动脚本

使用方法:
    $0 [scene_name] [options]

参数:
    scene_name          场景名称（默认: scene0000_00）
                       可选值: scene0000_00, scene0001_00, 等

选项:
    -h, --help         显示此帮助信息
    -p, --port PORT    指定端口（默认: 8085）
    --ultra-light      超轻量预览（最低压力，~60K点，推荐首选）
    --light            轻量预览（低压力，~228K点）
    -q, --quick        快速预览（平衡配置，~1.02M点）
    --balanced         标准轻量（增强预览，~1.02M点）
    --selective        选择性可视化（策略性低压，无视锥体）
    -f, --full         完整模式（所有帧，高质量，高压力）
    -d, --debug        调试模式（极少帧）
    -c, --camera-only  仅显示相机轨迹（稀疏点云）

示例:
    # 默认可视化（轻量配置）
    $0

    # 指定场景
    $0 scene0001_00

    # 超轻量预览（首先推荐尝试）
    $0 scene0000_00 --ultra-light

    # 轻量预览
    $0 scene0000_00 --light

    # 快速预览模式（平衡配置）
    $0 scene0000_00 --quick

    # 完整可视化（高压力）
    $0 scene0000_00 --full

    # 调试模式
    $0 scene0000_00 --debug

    # 自定义端口
    $0 scene0000_00 --ultra-light --port 8090

EOF
}

# 检查Python环境
check_python_env() {
    print_info "检查Python环境..."
    
    if ! command -v python &> /dev/null; then
        print_error "未找到Python，请先安装Python 3.10+"
        exit 1
    fi
    
    python_version=$(python --version 2>&1 | awk '{print $2}')
    print_info "Python版本: $python_version"
    
    # 检查必要的包
    # 尝试保证在名为 `vis_scannet` 的 conda 环境中安装依赖，避免污染 base 环境
    if command -v conda &> /dev/null; then
        CONDA_BASE=$(conda info --base 2>/dev/null || true)
        if [ -n "$CONDA_BASE" ] && [ -f "$CONDA_BASE/etc/profile.d/conda.sh" ]; then
            # 通过 source 激活 conda shell 功能以便使用 `conda activate`
            # shellcheck disable=SC1090
            source "$CONDA_BASE/etc/profile.d/conda.sh"
        fi

        # 尝试激活 vis_scannet 环境
        if conda env list | grep -qE "(^|\s)vis_scannet(\s|$)"; then
            print_info "激活 conda 环境: vis_scannet"
            conda activate vis_scannet || print_warn "无法激活 vis_scannet 环境，继续但请注意可能会污染 base 环境"
        else
            print_warn "未找到名为 'vis_scannet' 的 conda 环境，请先创建或手动激活。将继续在当前环境检查/安装依赖。"
        fi
    fi

    if ! python -c "import viser" 2>/dev/null; then
        print_warn "未安装viser，准备在 vis_scannet 环境中安装依赖..."
        # 在当前（应为 vis_scannet）环境中安装依赖
        pip install -r "$PROJECT_ROOT/requirements.txt"
    fi
    
    print_info "✓ Python环境检查通过"
}

# 检查SENS文件
check_sens_file() {
    local scene_name=$1
    local sens_file="${SCANNET_BASE_DIR}/${scene_name}/${scene_name}.sens"
    
    print_info "检查SENS文件: ${sens_file}" >&2
    
    if [ ! -f "$sens_file" ]; then
        print_error "SENS文件不存在: ${sens_file}" >&2
        print_info "请检查:" >&2
        print_info "  1. 场景名称是否正确: $scene_name" >&2
        print_info "  2. 配置的数据目录路径: ${SCANNET_BASE_DIR}/" >&2
        print_info "  3. 是否已下载ScanNet数据集" >&2
        print_info "" >&2
        print_info "路径配置说明:" >&2
        print_info "  - 相对路径: ../ScanNetv2 (相对于项目根目录)" >&2
        print_info "  - 绝对路径: /home/user/data/ScanNetv2 (完整系统路径)" >&2
        print_info "  - 当前使用的路径: ${SCANNET_BASE_DIR}" >&2
        print_info "  - 项目根目录: ${PROJECT_ROOT}" >&2
        exit 1
    fi
    
    file_size=$(du -h "$sens_file" | awk '{print $1}')
    print_info "✓ 找到SENS文件 (大小: ${file_size})" >&2
    
    echo "$sens_file"
}

# 主函数
main() {
    # 解析参数
    SCENE_NAME="$DEFAULT_SCENE"
    MODE="default"
    
    while [[ $# -gt 0 ]]; do
        case $1 in
            -h|--help)
                show_help
                exit 0
                ;;
            -p|--port)
                PORT="$2"
                shift 2
                ;;
            -q|--quick)
                MODE="quick"
                shift
                ;;
            -f|--full)
                MODE="full"
                shift
                ;;
            -d|--debug)
                MODE="debug"
                shift
                ;;
            -c|--camera-only)
                MODE="camera"
                shift
                ;;
            -*)
                print_error "未知选项: $1"
                show_help
                exit 1
                ;;
            *)
                SCENE_NAME="$1"
                shift
                ;;
        esac
    done
    
    print_info "========================================"
    print_info "  ScanNetv2 可视化工具"
    print_info "========================================"
    print_info "场景: ${SCENE_NAME}"
    print_info "模式: ${MODE}"
    print_info "端口: ${PORT}"
    print_info "========================================"
    
    # 检查环境
    check_python_env
    
    # 检查文件
    SENS_FILE=$(check_sens_file "$SCENE_NAME")
    
    # 根据模式设置参数
    case $MODE in
        ultra-light)
            print_info "使用超轻量预览模式（最低压力，~60K点）"
            CMD="python vis_scannet.py \
                --sens_file \"$SENS_FILE\" \
                --max_frames 50 \
                --frame_stride 10 \
                --depth_downsample 5 \
                --max_depth 6.0 \
                --point_size 0.003 \
                --no_frustum \
                --port $PORT"
            ;;
        light)
            print_info "使用轻量预览模式（低压力，~228K点）"
            CMD="python vis_scannet.py \
                --sens_file \"$SENS_FILE\" \
                --max_frames 100 \
                --frame_stride 8 \
                --depth_downsample 4 \
                --max_depth 7.0 \
                --point_size 0.004 \
                --no_frustum \
                --port $PORT"
            ;;
        quick)
            print_info "使用快速预览模式（平衡配置）"
            CMD="python vis_scannet.py \
                --sens_file \"$SENS_FILE\" \
                --max_frames 150 \
                --frame_stride 5 \
                --depth_downsample 3 \
                --max_depth 7.5 \
                --point_size 0.005 \
                --frustum_scale 0.2 \
                --port $PORT"
            ;;
        balanced)
            print_info "使用标准轻量模式（增强预览，~1.02M点）"
            CMD="python vis_scannet.py \
                --sens_file \"$SENS_FILE\" \
                --max_frames 200 \
                --frame_stride 4 \
                --depth_downsample 3 \
                --max_depth 8.0 \
                --point_size 0.005 \
                --frustum_scale 0.25 \
                --port $PORT"
            ;;
        selective)
            print_info "使用选择性可视化（策略性低压，无视锥体）"
            CMD="python vis_scannet.py \
                --sens_file \"$SENS_FILE\" \
                --max_frames 300 \
                --frame_stride 20 \
                --depth_downsample 4 \
                --max_depth 6.0 \
                --point_size 0.006 \
                --no_frustum \
                --port $PORT"
            ;;
        full)
            print_info "使用完整可视化模式（可能需要较长时间）"
            CMD="python vis_scannet.py \
                --sens_file \"$SENS_FILE\" \
                --frame_stride 2 \
                --depth_downsample 2 \
                --port $PORT"
            ;;
        debug)
            print_info "使用调试模式（仅10帧）"
            CMD="python vis_scannet.py \
                --sens_file \"$SENS_FILE\" \
                --max_frames 10 \
                --frame_stride 1 \
                --depth_downsample 2 \
                --port $PORT"
            ;;
        camera)
            print_info "使用相机轨迹模式（稀疏点云）"
            CMD="python vis_scannet.py \
                --sens_file \"$SENS_FILE\" \
                --frame_stride 5 \
                --depth_downsample 8 \
                --frustum_scale 0.5 \
                --port $PORT"
            ;;
        *)
            print_info "使用默认模式（轻量配置）"
            CMD="python vis_scannet.py \
                --sens_file \"$SENS_FILE\" \
                --max_frames 100 \
                --frame_stride 8 \
                --depth_downsample 4 \
                --max_depth 7.0 \
                --point_size 0.004 \
                --no_frustum \
                --port $PORT"
            ;;
    esac
    
    print_info ""
    print_info "启动可视化服务..."
    print_info "命令: $CMD"
    print_info ""
    
    # 执行命令
    eval $CMD
}

# 运行主函数
main "$@"
