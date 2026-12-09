from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    return LaunchDescription([
        Node(package='topic_service_action', executable='robot_server', output='screen'),
        Node(package='topic_service_action', executable='robot_controller', output='screen'),
    ])
