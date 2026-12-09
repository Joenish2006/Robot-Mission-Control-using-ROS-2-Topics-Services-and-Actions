# Robot Mission Control using ROS 2 Topics, Services and Actions

A ROS 2 Humble workspace that shows all three ROS 2 communication types, first with
standard message types and then with custom interfaces.

## Packages

| Package | Type | What it contains |
|---|---|---|
| `robot_interfaces` | ament_cmake | Custom interfaces: `srv/SetSpeed.srv` and `action/MoveRobot.action` |
| `topic_service_action` | ament_python | Example nodes, plus a robot demo that uses all three types |

### Executables (`ros2 run topic_service_action <name>`)

| Name | Type | Description |
|---|---|---|
| `talker` / `listener` | Topic | `std_msgs/String` on `chatter` |
| `add_server` / `add_client` | Service | `example_interfaces/AddTwoInts` on `add_two_ints` |
| `fib_server` / `fib_client` | Action | `example_interfaces/Fibonacci` on `fibonacci` |
| `robot_server` | All three | Publishes `/robot_position`, serves `/set_speed`, runs action `/move_robot` |
| `robot_controller` | All three | Watches the position, sets the speed, then sends move goals for a 3-step mission |

## Run with Docker (any OS)

Requires Docker (Docker Desktop on macOS and Windows). From the repository root:

```bash
docker build -t ros2-tsa:humble docker
docker run -it --rm -v "$(pwd)":/home/ros/ros2_ws ros2-tsa:humble
```

On Windows PowerShell, use `-v "${PWD}:/home/ros/ros2_ws"`.

Inside the container:

```bash
colcon build
source install/setup.bash
ros2 launch topic_service_action robot_system.launch.py
```

The controller runs three steps (speed 2.0 to target 10.0, speed 5.0 to 0.0, speed 1.5 to 4.5)
and ends with `===== MISSION COMPLETE =====`.

To run the nodes from more than one terminal, open another shell in the same container with
`docker exec -it <container> bash`.

## Run natively (Ubuntu 22.04 with ROS 2 Humble)

```bash
source /opt/ros/humble/setup.bash
colcon build
source install/setup.bash
ros2 launch topic_service_action robot_system.launch.py
```
