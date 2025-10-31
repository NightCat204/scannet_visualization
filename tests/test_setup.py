#!/usr/bin/env python3
"""
ScanNetv2 可视化工具 - 测试脚本
检查依赖安装和基本功能
"""

import sys
import os

def print_header(text):
    print(f"\n{'='*60}")
    print(f"  {text}")
    print('='*60)

def check_python_version():
    """检查Python版本"""
    print_header("检查Python版本")
    version = sys.version_info
    print(f"Python版本: {version.major}.{version.minor}.{version.micro}")
    
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("❌ Python版本过低，需要Python 3.8+")
        return False
    else:
        print("✅ Python版本符合要求")
        return True

def check_dependencies():
    """检查必要的依赖包"""
    print_header("检查依赖包")
    
    dependencies = {
        'numpy': 'NumPy',
        'cv2': 'OpenCV',
        'viser': 'Viser',
        'scipy': 'SciPy',
        'PIL': 'Pillow',
    }
    
    all_ok = True
    for module_name, display_name in dependencies.items():
        try:
            if module_name == 'cv2':
                import cv2
                version = cv2.__version__
            elif module_name == 'PIL':
                from PIL import Image
                version = Image.__version__ if hasattr(Image, '__version__') else "unknown"
            else:
                mod = __import__(module_name)
                version = getattr(mod, '__version__', 'unknown')
            
            print(f"✅ {display_name:15s} - 版本 {version}")
        except ImportError:
            print(f"❌ {display_name:15s} - 未安装")
            all_ok = False
    
    return all_ok

def check_conda_environment():
    """检查是否在 vis_scannet conda 环境中运行"""
    print_header("检查 Conda 环境")
    
    conda_env = os.environ.get('CONDA_DEFAULT_ENV', None)
    
    if conda_env == 'vis_scannet':
        print(f"✅ 当前在 conda 环境: {conda_env}")
        return True
    elif conda_env:
        print(f"⚠️  当前在 conda 环境: {conda_env}")
        print("   建议：conda activate vis_scannet")
        return False
    else:
        print("⚠️  未检测到 conda 环境")
        print("   建议：conda activate vis_scannet")
        return False


def check_optional_dependencies():
    """检查可选依赖（CUDA加速）"""
    print_header("检查可选依赖")
    
    optional = {
        'cupy': 'CuPy (CUDA加速)',
        'numba': 'Numba (JIT编译)',
        'trimesh': 'Trimesh (网格处理)',
    }
    
    for module_name, display_name in optional.items():
        try:
            mod = __import__(module_name)
            version = getattr(mod, '__version__', 'unknown')
            print(f"✅ {display_name:30s} - 版本 {version}")
        except ImportError:
            print(f"⚠️  {display_name:30s} - 未安装（可选）")

def test_sens_reader():
    """测试SENS读取器"""
    print_header("测试SENS读取器")
    
    try:
        # Add parent directory to path for importing utils
        sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        from utils.scannet_sens_reader import SensorData
        print("✅ SENS读取器模块导入成功")
        
        # 测试基本功能
        sensor_data = SensorData()
        print("✅ SensorData类实例化成功")
        return True
    except Exception as e:
        print(f"❌ SENS读取器测试失败: {e}")
        return False

def check_sens_file():
    """检查示例SENS文件"""
    print_header("检查示例数据")
    
    # ============================================================================
    # 配置项：请根据实际情况修改以下路径
    # ============================================================================
    # 相对路径示例（相对于此脚本位置）：
    #   relative_path = "../ScanNetv2/scene0000_00/scene0000_00.sens"
    # 绝对路径示例：
    #   absolute_path = "/home/<username>/data/ScanNetv2/scene0000_00/scene0000_00.sens"
    # ============================================================================
    relative_path = "../../ScanNetv2/scene0000_00/scene0000_00.sens"
    abs_path = os.path.abspath(os.path.join(os.path.dirname(__file__), relative_path))
    
    if os.path.exists(abs_path):
        size_mb = os.path.getsize(abs_path) / (1024 * 1024)
        print(f"✅ 找到示例SENS文件")
        print(f"   相对路径: {relative_path}")
        print(f"   绝对路径: {abs_path}")
        print(f"   大小: {size_mb:.2f} MB")
        return True
    else:
        print(f"⚠️  未找到示例SENS文件")
        print(f"   相对路径配置: {relative_path}")
        print(f"   预期绝对路径: {abs_path}")
        print(f"   当前脚本位置: {os.path.dirname(os.path.abspath(__file__))}")
        print(f"   这不影响工具使用，只是无法运行示例")
        return False

def test_basic_functionality():
    """测试基本功能"""
    print_header("测试基本功能")
    
    try:
        import numpy as np
        import cv2
        
        # 测试图像处理
        test_img = np.random.randint(0, 255, (100, 100, 3), dtype=np.uint8)
        test_img_resized = cv2.resize(test_img, (50, 50))
        print("✅ 图像处理测试通过")
        
        # 测试矩阵运算
        test_matrix = np.random.rand(4, 4)
        test_inv = np.linalg.inv(test_matrix)
        print("✅ 矩阵运算测试通过")
        
        # 测试深度数据处理
        test_depth = np.random.randint(0, 65535, (480, 640), dtype=np.uint16)
        test_depth_float = test_depth.astype(np.float32) / 1000.0
        print("✅ 深度数据处理测试通过")
        
        return True
    except Exception as e:
        print(f"❌ 基本功能测试失败: {e}")
        return False

def print_summary(results):
    """打印测试摘要"""
    print_header("测试摘要")
    
    all_critical_ok = all([
        results['python_version'],
        results['dependencies'],
        results['sens_reader'],
        results['basic_functionality']
    ])
    
    if all_critical_ok:
        print("✅ 所有核心功能测试通过！")
        print("\n可以开始使用ScanNetv2可视化工具了。")
        print("\n快速开始:")
        print("  bash scripts/run_vis.sh quick scene0000_00")
        print("\n或者:")
        print("  python vis_scannet.py --sens_file path/to/scene.sens")
    else:
        print("❌ 部分核心功能测试失败")
        print("\n请按照以下步骤修复:")
        
        if not results['dependencies']:
            print("\n1. 安装缺失的依赖:")
            print("   pip install -r requirements.txt")
            print("   或")
            print("   conda env create -f environment.yml")
        
        if not results['sens_reader']:
            print("\n2. 确保scannet_sens_reader.py在正确的位置")
        
        if not results['basic_functionality']:
            print("\n3. 检查NumPy和OpenCV是否正确安装")
    
    print("\n" + "="*60)

def main():
    """主测试函数"""
    print("\n" + "🔍 ScanNetv2 可视化工具 - 环境检查")
    print("   检查依赖安装和基本功能\n")
    
    results = {
        'conda_env': check_conda_environment(),
        'python_version': check_python_version(),
        'dependencies': check_dependencies(),
        'optional_dependencies': check_optional_dependencies(),
        'sens_reader': test_sens_reader(),
        'sens_file': check_sens_file(),
        'basic_functionality': test_basic_functionality(),
    }
    
    print_summary(results)
    
    # 返回退出码
    if results['python_version'] and results['dependencies'] and results['sens_reader']:
        return 0
    else:
        return 1

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
