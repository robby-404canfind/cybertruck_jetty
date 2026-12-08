import shlex
import xacro
from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, OpaqueFunction
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def start(context):
    share = Path(get_package_share_directory("cybertruck_jetty"))
    robot = share / "urdf" / "cybertruck.urdf"
    gz_share = Path(get_package_share_directory("ros_gz_sim"))
    world = LaunchConfiguration("world").perform(context)
    rgbd = LaunchConfiguration("rgbd").perform(context) == "true"
    description = (xacro.process_file(str(share / "urdf/rgbd.urdf.xacro")).toxml()
                   if rgbd else robot.read_text())
    bridge = "rgbd_bridge.yaml" if rgbd else "bridge.yaml"
    args = ["-r", world]
    if LaunchConfiguration("gui").perform(context).lower() == "false":
        args[:0] = ["-s", "--headless-rendering"]
    return [
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(str(gz_share / "launch" / "gz_sim.launch.py")),
            launch_arguments={"gz_args": shlex.join(args), "on_exit_shutdown": "true"}.items(),
        ),
        Node(package="ros_gz_sim", executable="create", output="screen",
             arguments=["-world", LaunchConfiguration("world_name"), "-topic", "/robot_description",
                        "-name", "cybertruck", "-x", LaunchConfiguration("x"),
                        "-y", LaunchConfiguration("y"), "-z", LaunchConfiguration("z"),
                        "-Y", LaunchConfiguration("yaw")]),
        Node(package="ros_gz_bridge", executable="parameter_bridge", output="screen",
             parameters=[{"config_file": str(share / "config" / bridge)}]),
        Node(package="robot_state_publisher", executable="robot_state_publisher",
             parameters=[{"use_sim_time": True,
                          "robot_description": ParameterValue(description, value_type=str)}]),
    ]


def generate_launch_description():
    share = Path(get_package_share_directory("cybertruck_jetty"))
    return LaunchDescription([
        DeclareLaunchArgument("world", default_value=str(share / "worlds" / "practice.sdf")),
        DeclareLaunchArgument("world_name", default_value="practice"),
        DeclareLaunchArgument("gui", default_value="true", choices=["true", "false"]),
        DeclareLaunchArgument("x", default_value="0"),
        DeclareLaunchArgument("y", default_value="0"),
        DeclareLaunchArgument("z", default_value="0.58"),
        DeclareLaunchArgument("yaw", default_value="0"),
        DeclareLaunchArgument("rgbd", default_value="false", choices=["true", "false"]),
        OpaqueFunction(function=start),
    ])
