"""
Gazebo Harmonic simulation of the Proxima rover with ros2_control.
"""

import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import (
    AppendEnvironmentVariable,
    DeclareLaunchArgument,
    IncludeLaunchDescription,
    OpaqueFunction,
    RegisterEventHandler,
)
from launch.conditions import IfCondition
from launch.event_handlers import OnProcessExit
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import Command, LaunchConfiguration, PythonExpression
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def _spawner(controller):
    return Node(
        package="controller_manager",
        executable="spawner",
        arguments=[
            controller,
            "--controller-manager",
            "/controller_manager",
            "--controller-manager-timeout",
            "60",
        ],
        output="screen",
    )


def _world_names(worlds_dir):
    return sorted(f[:-4] for f in os.listdir(worlds_dir) if f.endswith(".sdf"))


def _gz_sim(context, worlds_dir):
    world = LaunchConfiguration("world").perform(context)
    if not world.endswith(".sdf") and os.sep not in world:
        world = os.path.join(worlds_dir, world + ".sdf")
    if not os.path.isfile(world):
        raise RuntimeError(
            f"World '{world}' not found. Available worlds: {', '.join(_world_names(worlds_dir))}"
        )

    return [
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                os.path.join(
                    get_package_share_directory("ros_gz_sim"),
                    "launch",
                    "gz_sim.launch.py",
                )
            ),
            launch_arguments={
                "gz_args": [
                    "-r -v 2 ",
                    PythonExpression(
                        [
                            "'-s --headless-rendering ' if '",
                            LaunchConfiguration("headless"),
                            "' == 'true' else ''",
                        ]
                    ),
                    world,
                ],
                "on_exit_shutdown": "true",
            }.items(),
        )
    ]


def generate_launch_description():
    gazebo_pkg = get_package_share_directory("proxima_sim_gazebo")
    worlds_dir = os.path.join(gazebo_pkg, "worlds")
    description_pkg = get_package_share_directory("proxima_description")
    controllers_yaml = os.path.join(
        get_package_share_directory("proxima_bringup"),
        "config",
        "proxima_controllers.yaml",
    )

    robot_description = ParameterValue(
        Command(
            [
                "xacro ",
                os.path.join(description_pkg, "robots", "proxima.urdf.xacro"),
                " sim:=true",
                " manipulator:=",
                LaunchConfiguration("manipulator"),
                " controllers_yaml:=",
                controllers_yaml,
            ]
        ),
        value_type=str,
    )

    # package://proxima_description/... meshes are resolved against GZ_SIM_RESOURCE_PATH
    resource_path_description = AppendEnvironmentVariable(
        "GZ_SIM_RESOURCE_PATH", os.path.dirname(description_pkg)
    )

    # model:// URIs of the worlds
    resource_path_models = AppendEnvironmentVariable(
        "GZ_SIM_RESOURCE_PATH", os.path.join(gazebo_pkg, "models")
    )

    gz_sim = OpaqueFunction(function=_gz_sim, args=[worlds_dir])

    spawn_robot_enabled = IfCondition(LaunchConfiguration("spawn_robot"))

    robot_state_publisher = Node(
        condition=spawn_robot_enabled,
        package="robot_state_publisher",
        executable="robot_state_publisher",
        parameters=[{"robot_description": robot_description, "use_sim_time": True}],
        output="screen",
    )

    spawn_robot = Node(
        condition=spawn_robot_enabled,
        package="ros_gz_sim",
        executable="create",
        arguments=[
            "-topic",
            "robot_description",
            "-name",
            "proxima",
            "-x",
            LaunchConfiguration("x"),
            "-y",
            LaunchConfiguration("y"),
            "-z",
            LaunchConfiguration("z"),
            "-Y",
            LaunchConfiguration("yaw"),
        ],
        output="screen",
    )

    bridge = Node(
        package="ros_gz_bridge",
        executable="parameter_bridge",
        parameters=[
            {
                "config_file": os.path.join(gazebo_pkg, "config", "gz_bridge.yaml"),
                "use_sim_time": True,
            }
        ],
        output="screen",
    )

    spawn_controllers_after_robot = RegisterEventHandler(
        OnProcessExit(
            target_action=spawn_robot,
            on_exit=[_spawner("joint_state_broadcaster")],
        ),
        condition=spawn_robot_enabled,
    )

    return LaunchDescription(
        [
            DeclareLaunchArgument(
                "manipulator",
                default_value="none",
                choices=["none", "6DOF"],
                description="Which manipulator variant is simulated",
            ),
            DeclareLaunchArgument(
                "world",
                default_value="empty",
                description="World name ("
                + ", ".join(_world_names(worlds_dir))
                + ") or path to an SDF file",
            ),
            DeclareLaunchArgument(
                "headless",
                default_value="false",
                choices=["true", "false"],
                description="Run the Gazebo server without the GUI",
            ),
            DeclareLaunchArgument(
                "spawn_robot",
                default_value="true",
                choices=["true", "false"],
                description="Spawn the rover (robot_state_publisher, "
                "model and controllers); false = world only",
            ),
            DeclareLaunchArgument("x", default_value="0.0"),
            DeclareLaunchArgument("y", default_value="0.0"),
            DeclareLaunchArgument("z", default_value="0.05"),
            DeclareLaunchArgument("yaw", default_value="0.0"),
            resource_path_description,
            resource_path_models,
            gz_sim,
            robot_state_publisher,
            spawn_robot,
            bridge,
            spawn_controllers_after_robot,
        ]
    )
