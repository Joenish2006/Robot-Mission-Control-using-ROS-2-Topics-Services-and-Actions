"""Controller node: uses all three ROS 2 communication types to run a mission.

  TOPIC   subscribes to /robot_position to watch the robot
  SERVICE calls /set_speed before each move
  ACTION  sends /move_robot goals and receives feedback + result

Mission: each step = (speed, target).
"""
import rclpy
from rclpy.node import Node
from rclpy.action import ActionClient
from std_msgs.msg import Float64
from robot_interfaces.srv import SetSpeed
from robot_interfaces.action import MoveRobot

MISSION = [(2.0, 10.0), (5.0, 0.0), (1.5, 4.5)]


class RobotController(Node):
    def __init__(self):
        super().__init__('robot_controller')
        self.last_position = None

        # TOPIC subscriber
        self.create_subscription(Float64, 'robot_position', self.position_callback, 10)
        # SERVICE client
        self.speed_client = self.create_client(SetSpeed, 'set_speed')
        # ACTION client
        self.move_client = ActionClient(self, MoveRobot, 'move_robot')

        self.step = 0
        self.speed_client.wait_for_service()
        self.move_client.wait_for_server()
        self.get_logger().info(f'Connected to robot. Mission has {len(MISSION)} steps.')
        self.run_step()

    # ---------- TOPIC ----------
    def position_callback(self, msg):
        if msg.data != self.last_position:
            self.get_logger().info(f'[TOPIC] Robot position: {msg.data:.1f}')
            self.last_position = msg.data

    # ---------- SERVICE ----------
    def run_step(self):
        if self.step >= len(MISSION):
            self.get_logger().info('===== MISSION COMPLETE =====')
            rclpy.shutdown()
            return
        speed, target = MISSION[self.step]
        self.get_logger().info(f'===== Step {self.step + 1}: speed={speed}, target={target} =====')
        self.speed_client.call_async(SetSpeed.Request(speed=speed)) \
            .add_done_callback(lambda f: self.on_speed_set(f, target))

    def on_speed_set(self, future, target):
        res = future.result()
        self.get_logger().info(f'[SERVICE] {res.message}')
        if res.success:
            self.send_move_goal(target)

    # ---------- ACTION ----------
    def send_move_goal(self, target):
        self.get_logger().info(f'[ACTION] Sending goal: move to {target}')
        self.move_client.send_goal_async(MoveRobot.Goal(target=target),
                                         feedback_callback=self.on_feedback) \
            .add_done_callback(self.on_goal_response)

    def on_goal_response(self, future):
        goal_handle = future.result()
        if not goal_handle.accepted:
            self.get_logger().error('[ACTION] Goal rejected')
            rclpy.shutdown()
            return
        goal_handle.get_result_async().add_done_callback(self.on_result)

    def on_feedback(self, msg):
        fb = msg.feedback
        self.get_logger().info(f'[ACTION] Feedback: at {fb.current_position:.1f}, '
                               f'{fb.distance_left:.1f} left')

    def on_result(self, future):
        res = future.result().result
        self.get_logger().info(f'[ACTION] Result: {res.message} '
                               f'(final position {res.final_position:.1f})')
        self.step += 1
        self.run_step()


def main():
    rclpy.init()
    node = RobotController()
    try:
        rclpy.spin(node)
    except Exception:
        pass
    rclpy.try_shutdown()
