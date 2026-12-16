# proxima_sim_gazebo package
Gazebo Harmonic simulation of the Proxima rover: worlds, ros_gz bridge, ros2_control (gz_ros2_control)

## Launching

Build the workspace and source it:

```bash
cd ~/proxima_ws
colcon build --symlink-install
source install/setup.bash
```

Run the simulation (the `empty` world by default):

```bash
ros2 launch proxima_sim_gazebo proxima_sim_gazebo.launch.py
```

Choose a world by its name:

```bash
ros2 launch proxima_sim_gazebo proxima_sim_gazebo.launch.py world:=erc2025_medium
```

| World | Description |
|---|---|
| `empty` | Flat ground |
| `obstacles` | Flat ground with an obstacle course |
| `square_base`, `square_medium`, `square_dense` | 40 x 40 m square yard |
| `erc2025_base`, `erc2025_medium`, `erc2025_dense` | ERC 2025 Mars Yard |
| `erc2026_base`, `erc2026_medium`, `erc2026_dense` | ERC 2026 Mars Yard |

`base` is the bare terrain with ArUco landmarks. `medium` and `dense` add rocks, slabs and
shards (and the gravel texture on the ERC yards).
`world` also accepts a path to any SDF file.

### Arguments

| Argument | Default | Description |
|---|---|---|
| `world` | `empty` | World name or path to an SDF file |
| `headless` | `false` | Run the Gazebo server without the GUI |
| `manipulator` | `none` | Manipulator variant: `none` or `6DOF` |
| `spawn_robot` | `true` | Spawn the rover (robot_state_publisher, model, controllers); `false` starts only the world |
| `x`, `y`, `z`, `yaw` | `0.0`, `0.0`, `0.05`, `0.0` | Spawn pose of the rover |

Example:

```bash
ros2 launch proxima_sim_gazebo proxima_sim_gazebo.launch.py world:=square_dense headless:=true manipulator:=6DOF
```

Run `ros2 launch proxima_sim_gazebo proxima_sim_gazebo.launch.py --show-args` to list all arguments.
