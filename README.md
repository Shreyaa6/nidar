# NIDAR AirMouse

Live 2D mapping and A* path preview on a Raspberry Pi with a physical YDLIDAR X2. Used on Ubuntu 24.04 ARM64 with ROS 2 Jazzy.

The X2 publishes `/scan`. RF2O estimates the scanner's planar motion, SLAM Toolbox publishes the 5 cm occupancy grid on `/map`, and Nav2 NavFn can publish an A* path on `/plan`. The browser viewer also reads the scanner pose from ROS TF.

## Install on the Pi

Clone this repository on the Pi and run these setup commands from its root. The workspace uses external ROS dependencies and the pinned upstream versions below.

```bash
sudo apt update
sudo apt install git cmake build-essential libeigen3-dev python3-colcon-common-extensions \
  ros-jazzy-slam-toolbox ros-jazzy-nav2-planner ros-jazzy-nav2-navfn-planner \
  ros-jazzy-nav2-lifecycle-manager
mkdir -p ~/airmouse_ws/src
cp -r bringup ~/airmouse_ws/
cd ~/airmouse_ws
git clone https://github.com/YDLIDAR/YDLidar-SDK.git ydlidar-sdk
git -C ydlidar-sdk checkout e008f32ed7477c6351b49e2215f8fc5a797b8959
git clone --branch humble https://github.com/YDLIDAR/ydlidar_ros2_driver.git src/ydlidar_ros2_driver
git -C src/ydlidar_ros2_driver checkout fea86b66ab0ecc67c20901eec7f6071528109b18
git clone --branch ros2 https://github.com/MAPIRlab/rf2o_laser_odometry.git src/rf2o_laser_odometry
git -C src/rf2o_laser_odometry checkout b38c68e46387b98845ecbfeb6660292f967a00d3
cmake -S ydlidar-sdk -B ydlidar-sdk/build -DCMAKE_INSTALL_PREFIX="$PWD/sdk-install"
cmake --build ydlidar-sdk/build -j2
cmake --install ydlidar-sdk/build
source /opt/ros/jazzy/setup.bash
LIBRARY_PATH="$PWD/sdk-install/lib${LIBRARY_PATH:+:$LIBRARY_PATH}" \
  colcon build --symlink-install --parallel-workers 2 \
  --cmake-args "-DCMAKE_PREFIX_PATH=$PWD/sdk-install"
```

Connect the X2 and check its serial device with `ls -l /dev/serial/by-id/`. Your Pi account needs access to the device, typically through the `dialout` group. See [mapping and planner commands](bringup/README.md) to start the launch, select a goal, and request a return path.

## Live browser view

Run on the Pi in a separate terminal while mapping is active:

```bash
source /opt/ros/jazzy/setup.bash
python3 ~/airmouse_ws/bringup/map_viewer.py
```

From your laptop, substitute your Pi's username and address:

```bash
ssh -N -L 127.0.0.1:8765:127.0.0.1:8765 <pi-user>@<pi-host>
```

Open [the local map viewer](http://127.0.0.1:8765/). It displays the live grid, scanner pose, and newly published paths. A* is for path preview and the return goal is entered manually.

## Configuration sources

The SLAM parameters are adapted from the [SLAM Toolbox async example](https://github.com/SteveMacenski/slam_toolbox). The X2 parameters are adapted from the [YDLIDAR ROS 2 driver X2 example](https://github.com/YDLIDAR/ydlidar_ros2_driver/blob/humble/params/X2.yaml).
