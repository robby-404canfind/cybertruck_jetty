import os
from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, OpaqueFunction, SetEnvironmentVariable
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration


def start(context):
    share = Path(get_package_share_directory("cybertruck_jetty"))
    assets = Path(LaunchConfiguration("terrain").perform(context)).expanduser().resolve()
    if not (assets / "mars_terrain/model.config").is_file():
        raise RuntimeError("Prepare the Mars terrain with tools/prepare_mars.py first (see README).")
    resources = os.pathsep.join(filter(None, [str(assets), str(share.parent),
                                              os.getenv("GZ_SIM_RESOURCE_PATH")]))
    return [
        SetEnvironmentVariable("GZ_SIM_RESOURCE_PATH", resources),
        IncludeLaunchDescription(PythonLaunchDescriptionSource(str(share / "launch/drive.launch.py")),
            launch_arguments={"world": str(share / "worlds/mars_rgbd.sdf"), "world_name": "default",
                              "gui": LaunchConfiguration("gui"), "rgbd": "true", "x": "11", "y": "17",
                              "z": "0.8", "yaw": "3.14159265"}.items()),
    ]


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument("gui", default_value="true", choices=["true", "false"]),
        DeclareLaunchArgument("terrain", default_value=str(Path.home() / ".local/share/cybertruck_jetty/mars")),
        OpaqueFunction(function=start),
    ])
