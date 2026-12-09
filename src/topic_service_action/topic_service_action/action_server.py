import time
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.action import ActionServer
from example_interfaces.action import Fibonacci


class FibonacciServer(Node):
    def __init__(self):
        super().__init__('fibonacci_action_server')
        self.server = ActionServer(self, Fibonacci, 'fibonacci', self.execute)
        self.get_logger().info('Action "fibonacci" ready')

    def execute(self, goal_handle):
        order = goal_handle.request.order
        self.get_logger().info(f'Executing goal: order={order}')
        feedback = Fibonacci.Feedback()
        feedback.sequence = [0, 1]
        for i in range(1, order):
            feedback.sequence.append(feedback.sequence[i] + feedback.sequence[i - 1])
            self.get_logger().info(f'Feedback: {list(feedback.sequence)}')
            goal_handle.publish_feedback(feedback)
            time.sleep(0.5)
        goal_handle.succeed()
        result = Fibonacci.Result()
        result.sequence = feedback.sequence
        return result


def main():
    rclpy.init()
    node = FibonacciServer()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    node.destroy_node()
    rclpy.try_shutdown()
