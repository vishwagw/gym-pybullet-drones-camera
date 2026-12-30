"""Posed onboard camera recording for gym-pybullet-drones.

Records images from a camera rigidly mounted on a simulated drone, together
with the exact camera-to-world pose of every frame, pinhole intrinsics and,
optionally, metric depth.
"""
from gpd_camera.recorder import (R_BODY_FROM_CV,
                                 CameraRecorder,
                                 camera_pose_to_view_matrix,
                                 depth_buffer_to_metric,
                                 projection_matrix_to_intrinsics,
                                 view_matrix_to_camera_pose)

__version__ = "0.1.0"

__all__ = ["CameraRecorder",
           "camera_pose_to_view_matrix",
           "view_matrix_to_camera_pose",
           "projection_matrix_to_intrinsics",
           "depth_buffer_to_metric",
           "R_BODY_FROM_CV",
           "__version__"]
