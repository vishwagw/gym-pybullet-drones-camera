# gym-pybullet-drones-camera

[![tests](https://github.com/vishwagw/gym-pybullet-drones-camera/actions/workflows/ci.yml/badge.svg)](https://github.com/vishwagw/gym-pybullet-drones-camera/actions/workflows/ci.yml)

Posed onboard camera recording for [gym-pybullet-drones](https://github.com/learnsyslab/gym-pybullet-drones).

`CameraRecorder` renders a camera rigidly mounted on a simulated drone and saves every frame together with its **exact camera-to-world pose**, **pinhole intrinsics** and, optionally, **metric depth**. The output is ready to use for visual odometry, SLAM, NeRF / Gaussian splatting, and action-conditioned world-model training data.

![RGB and metric depth from a recorded flight](https://raw.githubusercontent.com/vishwagw/gym-pybullet-drones-camera/main/docs/demo.gif)

It's a small add-on: it only reads public attributes of the aviary, so it works with any gym-pybullet-drones environment without modifying it.

## Install

gym-pybullet-drones isn't on PyPI, so install it from GitHub first:

```sh
pip install "gym-pybullet-drones @ git+https://github.com/learnsyslab/gym-pybullet-drones.git"
pip install gym-pybullet-drones-camera
```

Or, from source:

```sh
git clone https://github.com/vishwagw/gym-pybullet-drones-camera.git
cd gym-pybullet-drones-camera/
pip install -e ".[test]"
```

## Quick start

Record a climbing-circle flight through the obstacle scene (12 s at 12 FPS, RGB + depth):

```sh
gpd-record-camera --camera_hz 12 --duration_sec 12
# headless: add --gui false
```

Or use the recorder in your own loop:

```python
from gym_pybullet_drones.envs import CtrlAviary
from gpd_camera import CameraRecorder

env = CtrlAviary(gui=False)
env.reset(seed=0)

with CameraRecorder(env, "results/flight_0", drone=0, width=256, height=256,
                    fov_deg=90, pitch_deg=15, save_depth=True) as rec:
    for i in range(240):
        obs, *_ = env.step(action)   # your controller
        if i % 4 == 0:               # camera rate = control rate / 4
            rec.capture()
env.close()
```

`capture()` also returns the RGB image and the 4×4 camera pose, if you want them in memory.

## Output

```
results/flight_0/
├── images/000000.png, 000001.png, ...   RGB, uint8
├── depth/000000.npy, ...                metric z-depth in metres, float32 (save_depth=True)
├── poses.csv                            timestamp,tx,ty,tz,qx,qy,qz,qw
└── intrinsics.txt                       fx fy cx cy
```

**Conventions**

| | |
|---|---|
| Pose | camera-to-world transform `T_wc`, one row per image (TUM-style columns) |
| Camera axes | OpenCV: x right, y down, z forward |
| World frame | PyBullet world, z up |
| Quaternion | `[qx, qy, qz, qw]`, unit norm, `qw >= 0` |
| Timestamp | simulation time in seconds |
| Intrinsics | pinhole, pixel centres at integer coordinates |
| Depth | distance along the optical axis (z-depth), not range |

The pose is obtained by inverting the same view matrix used to render the frame, so poses and pixels match by construction. The test suite checks this end to end: it re-reads `poses.csv` and `intrinsics.txt` from disk, projects a known object, and compares the result with where the object was rendered (within 0.25 px). Images are always rendered with PyBullet's TinyRenderer, so the intrinsics are the same with and without the GUI.

Loading a frame:

```python
import numpy as np
from scipy.spatial.transform import Rotation

poses = np.genfromtxt("results/flight_0/poses.csv", delimiter=",", names=True)
fx, fy, cx, cy = np.loadtxt("results/flight_0/intrinsics.txt")

row = poses[0]
T_wc = np.eye(4)
T_wc[:3, :3] = Rotation.from_quat([row["qx"], row["qy"], row["qz"], row["qw"]]).as_matrix()
T_wc[:3, 3] = [row["tx"], row["ty"], row["tz"]]
```

## Camera options

| argument | default | meaning |
|---|---|---|
| `drone` | `0` | index of the drone carrying the camera |
| `width`, `height` | `256`, `256` | image size in pixels |
| `fov_deg` | `90` | vertical field of view |
| `pitch_deg` | `0` | downward tilt from the body x axis |
| `offset_m` | `[env.L, 0, 0]` | camera position in the body frame |
| `near`, `far` | `env.L`, `1000` | clipping planes |
| `save_depth` | `False` | also save metric depth maps |
| `shadow` | `True` | render shadows |
| `overwrite` | `False` | clear an existing recording in `output_folder` (otherwise raises `FileExistsError`) |

The camera is body-fixed: it rolls and pitches with the airframe like a real FPV camera. That differs from gym-pybullet-drones' built-in `_getDroneImages()`, whose camera keeps world z as its up vector.

## Notes

- **Cost.** Rendering is CPU-only: roughly 0.1–0.2 s for a 640×480 frame with depth, much less at 256×256. Call `capture()` at the camera rate you need, not on every physics step.
- **Requirements on the env.** The recorder reads `CLIENT`, `DRONE_IDS`, `L`, `PYB_FREQ` and `step_counter`, so any `BaseAviary` subclass works (`CtrlAviary`, `VelocityAviary`, `HoverAviary`, `MultiHoverAviary`, ...).
- **Helpers.** `camera_pose_to_view_matrix`, `view_matrix_to_camera_pose`, `projection_matrix_to_intrinsics` and `depth_buffer_to_metric` are exported, for converting PyBullet cameras you set up yourself.

## Tests

```sh
pytest
```

CI runs the tests against gym-pybullet-drones `main` on every push and once a week.

## License

MIT. This is an independent add-on, not part of or endorsed by the gym-pybullet-drones project.
