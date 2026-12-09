import os
from glob import glob
from setuptools import find_packages, setup

package_name = 'topic_service_action'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'), glob('launch/*.launch.py')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='joenish',
    maintainer_email='joenish@todo.todo',
    description='TODO: Package description',
    license='TODO: License declaration',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'talker = topic_service_action.topic_publisher:main',
            'listener = topic_service_action.topic_subscriber:main',
            'add_server = topic_service_action.service_server:main',
            'add_client = topic_service_action.service_client:main',
            'fib_server = topic_service_action.action_server:main',
            'fib_client = topic_service_action.action_client:main',
            'robot_server = topic_service_action.robot_server:main',
            'robot_controller = topic_service_action.robot_controller:main',
        ],
    },
)
