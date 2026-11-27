# AirMouse handheld mapping

This launcher assumes an upright YDLIDAR X2 and sets the reference
point at the scanner origin for a mapping rig. Update the static laser
transform and planner footprint before using it for an airframe.

```bash
cd ~/airmouse_ws
source /opt/ros/jazzy/setup.bash
source install/local_setup.bash
ros2 launch ./bringup/airmouse.launch.py serial_port:=/dev/ttyUSB0
```

In another Jazzy shell, verify with `ros2 topic hz /scan`, then
`ros2 run tf2_ros tf2_echo map base_link` after the map begins.
In RViz, set the fixed frame to `map` and add Map (`/map`), LaserScan
(`/scan`, Best Effort), and TF.

For an A* path preview, start the same launch with `planner:=true`.
Once a map exists, record the entrance coordinates from the TF output.
Replace the example goal below with known free coordinates on the map.
The planner starts from the current pose and publishes successful paths
on `/plan` for the Path display in RViz.

```bash
ros2 action send_goal /compute_path_to_pose nav2_msgs/action/ComputePathToPose \
  '{goal: {header: {frame_id: map}, pose: {position: {x: 1.0, y: 0.0}, orientation: {w: 1.0}}}, planner_id: GridBased, use_start: false}'
```

For a return path, request a fresh plan using the recorded entrance
coordinates as the goal. The planner can reuse any clear mapped corridor.
