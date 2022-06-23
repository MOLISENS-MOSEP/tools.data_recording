import os
from pathlib import Path

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch_ros.actions import Node

import launch.substitutions
from launch.substitutions import LaunchConfiguration

from ament_index_python import get_package_share_directory
import launch.substitutions
import launch_ros.actions

# assumes the param file has the given file_name and is under 
# "param" folder inside the given package_name
def get_param_file(package_name, file_name):
    """Helper function to get param file"""
    file_path = os.path.join(
        get_package_share_directory(package_name),
        'config',
        file_name)
    return launch.substitutions.LaunchConfiguration(
        'config', default=[file_path])



def generate_launch_description():


    data_recording_param_file = get_param_file('data_recording', 'data_recording.param.yaml')
    data_recording_param = DeclareLaunchArgument('data_recording_param', default_value=data_recording_param_file, description='parameter file for ARG configuration')

    folder_rosbag = str(Path.home()) + '/ARG/logs/bagfiles/'
    ld = LaunchDescription()
    data_recording_node = Node(
        package='data_recording',
        executable='data_recording',
        name='data_recording',
        output={
            'stdout': 'screen',
            'stderr': 'screen',
        },
        parameters=[
            LaunchConfiguration('data_recording_param'),
            {"output_directory": folder_rosbag, "storage_format": "mcap"}
        ],
        namespace='devbot',
    )

    ld.add_action(data_recording_param)
    ld.add_action(data_recording_node)
    return ld



