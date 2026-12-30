# Changelog

## 0.1.0

First release, extracted from [learnsyslab/gym-pybullet-drones#325](https://github.com/learnsyslab/gym-pybullet-drones/pull/325).

- `CameraRecorder`: body-fixed onboard camera writing RGB images, camera-to-world poses (`poses.csv`), pinhole intrinsics and optional metric depth
- `gpd-record-camera` command-line example (climbing-circle flight through the obstacle scene)
- Writing into an existing recording raises `FileExistsError` unless `overwrite=True`, so old frames are never mixed with a new `poses.csv`
- Quaternions computed with `scipy.spatial.transform.Rotation`
