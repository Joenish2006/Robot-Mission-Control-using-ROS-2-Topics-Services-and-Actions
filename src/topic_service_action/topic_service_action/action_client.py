import sys
import rclpy
from rclpy.node import Node
from rclpy.action import ActionClient
from example_interfaces.action import Fibonacci


class FibonacciClient(Node):
    def __init__(self):
        super().__init__('fibonacci_action_client')
        self.client = ActionClient(self, Fibonacci, 'fibonacci')

    def send_goal(self, order):
        self.get_logger().info('Waiting for action server...')
        self.client.wait_for_server()
        goal = Fibonacci.Goal()
        goal.order = order
        self.get_logger().info(f'Sending goal: order={order}')
        future = self.client.send_goal_async(goal, feedback_callback=self.on_feedback)
        future.add_done_callback(self.on_goal_response)

    def on_goal_response(self, future):
        goal_handle = future.result()
        if not goal_handle.accepted:
            self.get_logger().info('Goal rejected')
            rclpy.shutdown()
            return
        self.get_logger().info('Goal accepted')
        goal_handle.get_result_async().add_done_callback(self.on_result)

    def on_feedback(self, msg):
        self.get_logger().info(f'Received feedback: {list(msg.feedback.sequence)}')

    def on_result(self, future):
        self.get_logger().info(f'Result: {list(future.result().result.sequence)}')
        rclpy.shutdown()


def main():
    rclpy.init()
    order = int(sys.argv[1]) if len(sys.argv) > 1 else 10
    node = FibonacciClient()
    node.send_goal(order)
    rclpy.spin(node)
