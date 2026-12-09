"""Robot node: provides all three ROS 2 communication types.

  TOPIC   /robot_position (std_msgs/Float64)         -> publishes its position
  SERVICE /set_speed      (robot_interfaces/SetSpeed) -> changes its speed
  ACTION  /move_robot     (robot_interfaces/MoveRobot)-> moves to a target
"""
import time
import rclpy
from rclpy.node import Node
from rclpy.action import ActionServer
from rclpy.callback_groups import ReentrantCallbackGroup
from rclpy.executors import MultiThreadedExecutor, ExternalShutdownException
from std_msgs.msg import Float64
from robot_interfaces.srv import SetSpeed
from robot_interfaces.action import MoveRobot


class RobotServer(Node):
    def __init__(self):
        super().__init__('robot_server')
        self.position = 0.0
        self.speed = 1.0
        group = ReentrantCallbackGroup()  # lets topic/service run while action executes

        # TOPIC: publish position every 0.5 s
        self.pos_pub = self.create_publisher(Float64, 'robot_position', 10)
        self.create_timer(0.5, self.publish_position, callback_group=group)

        # SERVICE: set speed
        self.create_service(SetSpeed, 'set_speed', self.set_speed_callback,
                            callback_group=group)

        # ACTION: move to target
        ActionServer(self, MoveRobot, 'move_robot', self.move_callback,
                     callback_group=group)

        self.get_logger().info('Robot ready: topic /robot_position, '
                               'service /set_speed, action /move_robot')

    def publish_position(self):
        self.pos_pub.publish(Float64(data=self.position))

    def set_speed_callback(self, request, response):
        if request.speed <= 0.0:
            response.success = False
            response.message = f'Rejected speed {request.speed}: must be > 0'
        else:
            self.speed = request.speed
            response.success = True
            response.message = f'Speed set to {self.speed}'
        self.get_logger().info(f'[SERVICE] {response.message}')
        return response

    def move_callback(self, goal_handle):
        target = goal_handle.request.target
        self.get_logger().info(f'[ACTION] Moving from {self.position} to {target} '
                               f'at speed {self.speed}')
        feedback = MoveRobot.Feedback()
        while abs(target - self.position) > 1e-6:
            step = min(self.speed, abs(target - self.position))
            self.position += step if target > self.position else -step
            feedback.current_position = self.position
            feedback.distance_left = abs(target - self.position)
            goal_handle.publish_feedback(feedback)
            time.sleep(0.5)
        goal_handle.succeed()
        result = MoveRobot.Result()
        result.final_position = self.position
        result.message = f'Reached target {target}'
        self.get_logger().info(f'[ACTION] {result.message}')
        return result


def main():
    rclpy.init()
    node = RobotServer()
    executor = MultiThreadedExecutor()
    executor.add_node(node)
    try:
        executor.spin()
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    node.destroy_node()
    rclpy.try_shutdown()
