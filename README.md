# Cybertruck in Gazebo Sim

Open a terminal with Ctrl+Alt+T on Ubuntu 26.04 with ROS 2 Lyrical installed. Clone the package and build it in your workspace.

![The course Cybertruck on Mars in Gazebo Jetty.](images/mars.png)

```bash
source /opt/ros/lyrical/setup.bash
mkdir -p ~/ros2_ws/src
cd ~/ros2_ws/src
git clone https://github.com/robby-404canfind/cybertruck_jetty.git
cd ~/ros2_ws
rosdep install --from-paths src/cybertruck_jetty --ignore-src -r -y
colcon build --symlink-install --packages-select cybertruck_jetty
source install/setup.bash
ros2 launch cybertruck_jetty drive.launch.py
```

The package opens a flat practice area with an orange marker. Install the keyboard controller if needed with `sudo apt install ros-lyrical-teleop-twist-keyboard`. In a second terminal, start it and keep that terminal focused.

```bash
ros2 run teleop_twist_keyboard teleop_twist_keyboard
```

Press **i** to drive forward, **j** to turn left and **k** to stop. Look for the four rotating wheels in Gazebo. Compare their angles on `/joint_states` with the motion estimated on `/odom`. The vehicle uses the course’s four-wheel differential-drive arrangement. Its dimensions, collision shapes and masses are teaching approximations.

To supply your own world, set `world:=/absolute/path/to/world.sdf` and `world_name:=name_inside_sdf`. For worlds with external model assets, include their parent directory in `GZ_SIM_RESOURCE_PATH` before launching. Set `x`, `y` and `z` to a clear starting point. [Model credit](ATTRIBUTION.md)

## Mars world

Run the following once. The script downloads the course revision of the upstream rover repository and prepares the terrain in your user data directory. It copies the six referenced models, keeps their credit files and adapts the world to Jetty. [Upstream terrain](https://github.com/mgonzs13/ros2_rover/tree/537e3ad5ebef292d6c3cdad5f254c8add72d6435)

```bash
python3 ~/ros2_ws/src/cybertruck_jetty/tools/prepare_mars.py
```

## Part 5 Ch02 · Build the model and navigate on Mars

For the modeling lesson, [download the student model](https://github.com/robby-404canfind/cybertruck_jetty/raw/refs/heads/main/blender/Cybertruck-Student-Model.zip). Unzip it, then choose **File → Import → Wavefront (.obj)** in Blender and select `cybertruck.obj`. Keep the MTL beside the OBJ. The Blender file shows the assembled reference.

Prepare the terrain once as described above. Open each new terminal with Ctrl+Alt+T. Source the workspace if your terminal startup file does not already do so. Stop the flat practice world before starting the next one.

1. **Ch02-05 · Drive on Mars.** Open the world with the vehicle facing the rocks. Right-click the car and choose **Move To**. Wait for the wheels to settle.

   ```bash
   ros2 launch cybertruck_jetty mars.launch.py
   ```

2. **Ch02-06 · Build the RGB-D map.** Open a second terminal. Choose a new database name for each new mapping run. RTAB-Map will reopen an existing database at the same path.

   ```bash
   ros2 launch cybertruck_jetty mapping.launch.py database:="$HOME/.ros/cybertruck/mars-01.db"
   ```

   The launch starts the EKF automatically on both robot_localization 3.10 and 3.11. If the map stays empty, check `ros2 topic info /odom` in a new terminal. Expect one publisher. With 3.11, `ros2 lifecycle get /ekf_filter_node` should report `active`.

3. In a third terminal, start the keyboard controller. Select that terminal, drive forward until you have seen the rocks ahead, then back up along the same route. Press **k** to stop and **Ctrl+C** to release keyboard control. About six metres forward and three metres back gives enough mapped space for a short navigation goal.

   ```bash
   ros2 run teleop_twist_keyboard teleop_twist_keyboard
   ```

4. Leave the simulation and mapping running. Start navigation in the third terminal. In RViz, wait for the map and the vehicle footprint. Click **Nav2 Goal**, then click and drag inside the mapped free corridor to set both position and heading. Leave room for the entire vehicle. Compare the path in RViz with the movement and final stop in Gazebo.

   ```bash
   ros2 launch cybertruck_jetty navigation.launch.py
   ```

Stop the navigation, mapping and simulation terminals with Ctrl+C, in that order. RTAB-Map saves the database when mapping shuts down.
