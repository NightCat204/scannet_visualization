"""
ScanNetv2 可视化工具配置文件
用于集成到VGGT训练框架
"""

SCANNET_CONFIG = {
    # 数据路径配置
    "data_root": "/path/to/ScanNetv2",  # 修改为您的ScanNet数据根目录
    
    # 可视化默认参数
    "visualization": {
        "point_size": 0.005,
        "port": 8085,
        "show_frustum": True,
        "frustum_scale": 0.3,
        "max_depth": 8.0,
    },
    
    # 性能优化参数
    "performance": {
        "max_frames": None,  # None表示加载全部帧
        "frame_stride": 3,    # 帧采样步长
        "depth_downsample": 2,  # 深度图下采样因子
    },
    
    # SENS文件参数
    "sens": {
        "depth_scale": 1000.0,  # 深度单位：毫米到米
        "use_color_intrinsics": True,  # 使用彩色相机内参
    },
    
    # 场景列表（示例）
    "scenes": [
        "scene0000_00",
        "scene0001_00",
        # 添加更多场景...
    ],
}

# 与vis_dataset.py集成的路径配置
SCANNET_PATH_CONFIG = {
    'scannetv2': '/path/to/ScanNetv2',  # 修改为实际路径
}
