"""
ScanNetv2 Dataset Visualization Tool
Visualize ScanNetv2 RGB-D sequences with 3D point clouds and camera frustums
"""

import sys
import os

import warnings
warnings.filterwarnings('ignore')

import argparse
import numpy as np
import cv2
import viser
from pathlib import Path
import time
import logging
from typing import Optional, Tuple

# Import the SENS reader
from utils.scannet_sens_reader import load_sens_file

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def rotmat_to_wxyz(R_cw: np.ndarray) -> Tuple[float, float, float, float]:
    """Convert rotation matrix to quaternion (w, x, y, z)"""
    m = R_cw.astype(np.float64)
    tr = np.trace(m)
    
    if tr > 0.0:
        s = np.sqrt(tr + 1.0) * 2.0
        w = 0.25 * s
        x = (m[2, 1] - m[1, 2]) / s
        y = (m[0, 2] - m[2, 0]) / s
        z = (m[1, 0] - m[0, 1]) / s
    else:
        if m[0, 0] > m[1, 1] and m[0, 0] > m[2, 2]:
            s = np.sqrt(1.0 + m[0, 0] - m[1, 1] - m[2, 2]) * 2.0
            w = (m[2, 1] - m[1, 2]) / s
            x = 0.25 * s
            y = (m[0, 1] + m[1, 0]) / s
            z = (m[0, 2] + m[2, 0]) / s
        elif m[1, 1] > m[2, 2]:
            s = np.sqrt(1.0 + m[1, 1] - m[0, 0] - m[2, 2]) * 2.0
            w = (m[0, 2] - m[2, 0]) / s
            x = (m[0, 1] + m[1, 0]) / s
            y = 0.25 * s
            z = (m[1, 2] + m[2, 1]) / s
        else:
            s = np.sqrt(1.0 + m[2, 2] - m[0, 0] - m[1, 1]) * 2.0
            w = (m[1, 0] - m[0, 1]) / s
            x = (m[0, 2] + m[2, 0]) / s
            y = (m[1, 2] + m[2, 1]) / s
            z = 0.25 * s
    
    return (float(w), float(x), float(y), float(z))


def fov_aspect_from_K(K: np.ndarray, img_w: int, img_h: int) -> Tuple[float, float]:
    """Calculate field of view and aspect ratio from intrinsics"""
    fy = float(K[1, 1])
    fov_y = 2.0 * np.arctan((img_h * 0.5) / fy)
    aspect = float(img_w) / float(img_h)
    return fov_y, aspect


def project_depth_to_world(
    color_image: np.ndarray,
    depth_image: np.ndarray,
    K: np.ndarray,
    pose_c2w: np.ndarray,
    depth_scale: float = 1000.0,
    max_depth: float = 10.0,
    downsample: int = 1
) -> np.ndarray:
    """
    Project depth image to 3D world coordinates
    
    Args:
        color_image: (H, W, 3) RGB image
        depth_image: (H, W) depth in millimeters
        K: (3, 3) camera intrinsics
        pose_c2w: (4, 4) camera-to-world transformation
        depth_scale: depth unit conversion (default 1000 for mm to m)
        max_depth: maximum depth in meters
        downsample: downsampling factor for point cloud density
    
    Returns:
        (N, 6) array of [X, Y, Z, R, G, B] points
    """
    H, W = depth_image.shape
    
    # Downsample for efficiency
    if downsample > 1:
        H_new = H // downsample
        W_new = W // downsample
        depth_image = cv2.resize(depth_image, (W_new, H_new), interpolation=cv2.INTER_NEAREST)
        color_image = cv2.resize(color_image, (W_new, H_new), interpolation=cv2.INTER_LINEAR)
        H, W = H_new, W_new
        K = K.copy()
        K[0, 0] /= downsample  # fx
        K[1, 1] /= downsample  # fy
        K[0, 2] /= downsample  # cx
        K[1, 2] /= downsample  # cy
    
    # Create pixel grid
    i, j = np.meshgrid(np.arange(W), np.arange(H), indexing='xy')
    
    # Convert depth to meters and filter valid points
    depth_m = depth_image.astype(np.float32) / depth_scale
    valid_mask = (depth_m > 0) & (depth_m < max_depth) & np.isfinite(depth_m)
    
    if not np.any(valid_mask):
        logger.warning("No valid depth points found")
        return np.zeros((0, 6), dtype=np.float32)
    
    # Get valid pixels
    u = i[valid_mask].astype(np.float32)
    v = j[valid_mask].astype(np.float32)
    z = depth_m[valid_mask]
    
    # Backproject to camera space
    fx, fy = K[0, 0], K[1, 1]
    cx, cy = K[0, 2], K[1, 2]
    
    x = (u - cx) * z / fx
    y = (v - cy) * z / fy
    
    # Stack to (N, 3)
    points_cam = np.stack([x, y, z], axis=-1)
    
    # Transform to world coordinates
    R = pose_c2w[:3, :3]
    t = pose_c2w[:3, 3]
    points_world = (R @ points_cam.T).T + t
    
    # Get corresponding colors
    colors = color_image[valid_mask]
    
    # Combine points and colors
    point_cloud = np.hstack([points_world, colors]).astype(np.float32)
    
    return point_cloud


def visualize_scannet_with_viser(
    sens_file: str,
    point_size: float = 0.005,
    port: int = 8085,
    show_frustum: bool = True,
    frustum_scale: float = 0.3,
    max_frames: Optional[int] = None,
    frame_stride: int = 1,
    depth_downsample: int = 2,
    max_depth: float = 8.0,
    use_color_intrinsics: bool = True
):
    """
    Visualize ScanNetv2 data with Viser
    
    Args:
        sens_file: Path to .sens file
        point_size: Size of points in point cloud
        port: Viser server port
        show_frustum: Whether to show camera frustums
        frustum_scale: Scale of camera frustums
        max_frames: Maximum number of frames to load (None = all)
        frame_stride: Stride for frame selection (1 = all frames)
        depth_downsample: Downsampling factor for point clouds
        max_depth: Maximum depth in meters
        use_color_intrinsics: Use color camera intrinsics (vs depth)
    """
    logger.info(f"Loading ScanNet data from: {sens_file}")
    
    # Load SENS data
    start_time = time.time()
    sensor_data = load_sens_file(sens_file, max_frames=max_frames)
    load_time = time.time() - start_time
    logger.info(f"Data loaded in {load_time:.2f} seconds")
    
    # Get intrinsics
    if use_color_intrinsics:
        K = sensor_data.get_color_intrinsics_3x3()
        img_width = sensor_data.color_width
        img_height = sensor_data.color_height
    else:
        K = sensor_data.get_depth_intrinsics_3x3()
        img_width = sensor_data.depth_width
        img_height = sensor_data.depth_height
    
    logger.info(f"Camera intrinsics:\n{K}")
    logger.info(f"Image resolution: {img_width}x{img_height}")
    
    # Start Viser server
    server = viser.ViserServer(port=port)
    try:
        url = server.request_share_url()
        logger.info(f"Viser server started. Public URL: {url}")
    except Exception as e:
        logger.warning(f"Could not get share URL: {e}")
        logger.info(f"Local URL: http://localhost:{port}")
    
    # Add world frame
    server.scene.add_frame(name="/world")
    
    # Get scene name
    scene_name = Path(sens_file).stem
    
    # Select frames with stride
    total_frames = len(sensor_data.color_images)
    frame_indices = list(range(0, total_frames, frame_stride))
    logger.info(f"Visualizing {len(frame_indices)} frames (stride={frame_stride})")
    
    # Add GUI controls
    with server.gui.add_folder("ScanNet Visualization"):
        depth_range_slider = server.gui.add_slider(
            "Max Depth (m)",
            min=1.0,
            max=20.0,
            step=0.5,
            initial_value=max_depth,
        )
        point_size_slider = server.gui.add_slider(
            "Point Size",
            min=0.001,
            max=0.02,
            step=0.001,
            initial_value=point_size,
        )
        server.gui.add_markdown(
            content=f"**Scene:** {scene_name}\n\n"
                   f"**Total Frames:** {total_frames}\n\n"
                   f"**Displayed:** {len(frame_indices)}"
        )
    
    # Depth statistics
    depth_values = []
    
    # Process and visualize frames
    logger.info("Generating point clouds...")
    for idx, frame_idx in enumerate(frame_indices):
        color_img, depth_img, pose = sensor_data.get_frame_data(frame_idx)
        
        if color_img is None or depth_img is None:
            logger.warning(f"Skipping frame {frame_idx} (invalid data)")
            continue
        
        # Compute depth statistics
        valid_depth = depth_img[depth_img > 0].astype(np.float32) / 1000.0
        if len(valid_depth) > 0:
            depth_values.extend(valid_depth[valid_depth < max_depth].tolist())
        
        # Project to 3D
        point_cloud = project_depth_to_world(
            color_img, depth_img, K, pose,
            depth_scale=1000.0,
            max_depth=max_depth,
            downsample=depth_downsample
        )
        
        frame_name = f"/frame_{frame_idx:05d}"
        
        # Add point cloud
        if point_cloud.shape[0] > 0:
            server.scene.add_point_cloud(
                name=frame_name,
                points=point_cloud[:, :3],
                colors=point_cloud[:, 3:6].astype(np.uint8),
                point_size=point_size,
            )
        
        # Add camera frustum
        if show_frustum:
            # Convert camera-to-world to world-to-camera for visualization
            pose_w2c = np.linalg.inv(pose)
            R_cw = pose_w2c[:3, :3]
            
            # Camera center in world coordinates
            C_world = pose[:3, 3]
            
            # Rotation as quaternion
            wxyz = rotmat_to_wxyz(R_cw)
            
            # FOV and aspect ratio
            fov_y, aspect = fov_aspect_from_K(K, img_width, img_height)
            
            # Color: blue for first frame, gray for others
            color = (78, 120, 192) if frame_idx == frame_indices[0] else (80, 80, 80)
            
            server.scene.add_camera_frustum(
                name=frame_name + "_frustum",
                fov=float(fov_y),
                aspect=float(aspect),
                wxyz=wxyz,
                position=tuple(C_world.tolist()),
                scale=frustum_scale,
                color=color,
                image=color_img,
            )
        
        if (idx + 1) % 10 == 0:
            logger.info(f"  Processed {idx + 1}/{len(frame_indices)} frames")
    
    # Display depth statistics
    if depth_values:
        depth_array = np.array(depth_values)
        logger.info(f"Depth statistics:")
        logger.info(f"  Min: {depth_array.min():.3f} m")
        logger.info(f"  Max: {depth_array.max():.3f} m")
        logger.info(f"  Mean: {depth_array.mean():.3f} m")
        logger.info(f"  Median: {np.median(depth_array):.3f} m")
    
    logger.info("Visualization ready! Open the URL in your browser.")
    logger.info("Press Ctrl+C to exit.")
    
    # Keep server running
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        logger.info("Shutting down...")


def main():
    parser = argparse.ArgumentParser(
        description="Visualize ScanNetv2 RGB-D sequences",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter
    )
    
    # Required arguments
    parser.add_argument(
        "--sens_file",
        type=str,
        required=True,
        help="Path to .sens file. "
             "Examples: "
             "relative path: ../ScanNetv2/scene0000_00/scene0000_00.sens, "
             "absolute path: /home/user/data/ScanNetv2/scene0000_00/scene0000_00.sens"
    )
    
    # Visualization parameters
    parser.add_argument("--point_size", type=float, default=0.005,
                       help="Size of points in point cloud")
    parser.add_argument("--port", type=int, default=8085,
                       help="Viser server port")
    parser.add_argument("--no_frustum", action="store_true",
                       help="Disable camera frustum visualization")
    parser.add_argument("--frustum_scale", type=float, default=0.3,
                       help="Scale of camera frustums")
    
    # Data loading parameters
    parser.add_argument("--max_frames", type=int, default=None,
                       help="Maximum number of frames to load (None = all)")
    parser.add_argument("--frame_stride", type=int, default=1,
                       help="Stride for frame selection (1 = all frames)")
    parser.add_argument("--depth_downsample", type=int, default=2,
                       help="Downsampling factor for point clouds (higher = faster)")
    parser.add_argument("--max_depth", type=float, default=8.0,
                       help="Maximum depth in meters")
    parser.add_argument("--use_depth_intrinsics", action="store_true",
                       help="Use depth camera intrinsics instead of color")
    
    args = parser.parse_args()
    
    # Check if file exists
    if not os.path.exists(args.sens_file):
        logger.error(f"File not found: {args.sens_file}")
        logger.info("Please provide the correct path to your SENS file:")
        logger.info("  - Relative path: ../ScanNetv2/scene0000_00/scene0000_00.sens")
        logger.info("  - Absolute path: /home/user/data/ScanNetv2/scene0000_00/scene0000_00.sens")
        logger.info(f"Current working directory: {os.getcwd()}")
        return
    
    # Run visualization
    visualize_scannet_with_viser(
        sens_file=args.sens_file,
        point_size=args.point_size,
        port=args.port,
        show_frustum=not args.no_frustum,
        frustum_scale=args.frustum_scale,
        max_frames=args.max_frames,
        frame_stride=args.frame_stride,
        depth_downsample=args.depth_downsample,
        max_depth=args.max_depth,
        use_color_intrinsics=not args.use_depth_intrinsics
    )


if __name__ == "__main__":
    main()
