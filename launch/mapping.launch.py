from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, OpaqueFunction
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def start(context):
    share = Path(get_package_share_directory("cybertruck_jetty"))
    database = Path(LaunchConfiguration("database").perform(context)).expanduser().resolve()
    database.parent.mkdir(parents=True, exist_ok=True)
    camera = [("rgb/image", "/camera/image"), ("depth/image", "/camera/depth_image"),
              ("rgb/camera_info", "/camera/camera_info")]
    common = {"use_sim_time": True, "frame_id": "base_link", "qos": 2, "qos_camera_info": 2}
    grid = {"Grid/Sensor": "1", "Grid/RangeMax": "5.0", "Grid/CellSize": "0.1",
            "Grid/FlatObstacleDetected": "false", "Grid/MaxGroundAngle": "45",
            "Grid/ClusterRadius": "0.2", "Grid/RayTracing": "true",
            "Grid/MapFrameProjection": "true", "GridGlobal/MinSize": "20"}
    # RTAB-Map's grid settings are string parameters, even for numeric values.
    from launch_ros.parameter_descriptions import ParameterValue
    grid = {key: ParameterValue(value, value_type=str) for key, value in grid.items()}
    return [
        Node(package="robot_localization", executable="ekf_node", name="ekf_filter_node",
             parameters=[str(share / "config/ekf.yaml")], remappings=[("odometry/filtered", "/odom")]),
        Node(package="rtabmap_odom", executable="rgbd_odometry",
             parameters=[common, {"publish_tf": False, "approx_sync": False}],
             remappings=camera + [("odom", "/visual_odom")]),
        Node(package="rtabmap_slam", executable="rtabmap",
             parameters=[common, grid, {"database_path": str(database), "subscribe_depth": True,
                         "approx_sync": True, "approx_sync_max_interval": 0.06,
                         "qos_image": 2, "qos_odom": 1}], remappings=camera + [("odom", "/odom")]),
    ]


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument("database", default_value=str(Path.home() / ".ros/cybertruck/mars.db")),
        OpaqueFunction(function=start),
    ])
