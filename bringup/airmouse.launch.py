from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def include(package, filename, arguments=None):
    source = Path(get_package_share_directory(package)) / "launch" / filename
    return IncludeLaunchDescription(
        PythonLaunchDescriptionSource(str(source)),
        launch_arguments=(arguments or {}).items(),
    )


def generate_launch_description():
    planner = IfCondition(LaunchConfiguration("planner"))
    config = str(Path(__file__).with_name("planner.yaml"))
    return LaunchDescription([
        DeclareLaunchArgument("serial_port", default_value="/dev/ttyUSB0"),
        DeclareLaunchArgument("planner", default_value="false"),
        Node(package="ydlidar_ros2_driver", executable="ydlidar_ros2_driver_node",
             name="ydlidar_ros2_driver_node", output="screen",
             parameters=[str(Path(__file__).with_name("x2.yaml")),
                         {"port": ParameterValue(LaunchConfiguration("serial_port"), value_type=str)}]),
        Node(package="tf2_ros", executable="static_transform_publisher",
             arguments=["--frame-id", "base_link", "--child-frame-id", "laser"]),
        Node(package="rf2o_laser_odometry", executable="rf2o_laser_odometry_node",
             parameters=[{
                 "laser_scan_topic": "/scan", "odom_topic": "/odom_rf2o",
                 "publish_tf": True, "base_frame_id": "base_link",
                 "odom_frame_id": "odom", "init_pose_from_topic": "", "freq": 20.0,
             }]),
        include("slam_toolbox", "online_async_launch.py", {
            "slam_params_file": str(Path(__file__).with_name("slam.yaml")),
        }),
        Node(package="nav2_planner", executable="planner_server",
             parameters=[config], condition=planner),
        Node(package="nav2_lifecycle_manager", executable="lifecycle_manager",
             name="mapping_planner_lifecycle", condition=planner,
             parameters=[{"autostart": True, "node_names": ["planner_server"]}]),
    ])
