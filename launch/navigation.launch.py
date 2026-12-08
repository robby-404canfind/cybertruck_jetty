from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    share = Path(get_package_share_directory("cybertruck_jetty"))
    nav = Path(get_package_share_directory("nav2_bringup"))
    managed = ["controller_server", "planner_server", "smoother_server", "behavior_server",
               "velocity_smoother", "collision_monitor", "bt_navigator"]
    return LaunchDescription([
        DeclareLaunchArgument("rviz", default_value="true", choices=["true", "false"]),
        Node(package="rtabmap_util", executable="point_cloud_xyz",
             parameters=[{"use_sim_time": True, "decimation": 4, "qos": 2, "qos_camera_info": 2,
                          "max_depth": 6.0}], remappings=[("depth/image", "/camera/depth_image"),
                          ("depth/camera_info", "/camera/camera_info"), ("cloud", "/camera/points")]),
        Node(package="ros_gz_bridge", executable="parameter_bridge", name="nav_velocity_bridge",
             parameters=[{"config_file": str(share / "config/nav-bridge.yaml")}]),
        IncludeLaunchDescription(PythonLaunchDescriptionSource(str(nav / "launch/navigation_launch.py")),
            launch_arguments={"params_file": str(share / "config/nav2.yaml"), "use_sim_time": "true",
                              "use_composition": "false", "autostart": "false"}.items()),
        Node(package="nav2_lifecycle_manager", executable="lifecycle_manager",
             name="lifecycle_manager_nav2", parameters=[{"use_sim_time": True, "autostart": True,
                                                         "node_names": managed}]),
        Node(package="rviz2", executable="rviz2", arguments=["-d", str(share / "rviz/mars.rviz")],
             parameters=[{"use_sim_time": True}], condition=IfCondition(LaunchConfiguration("rviz"))),
    ])
