from setuptools import setup
import os
from glob import glob

package_name = 'data_recording'

setup(
    name=package_name,
    version='0.9.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'), glob('launch/*')),
        (os.path.join('share', package_name, 'config'), glob('config/*'))
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Markus Schratter',
    maintainer_email='markus.schratter@v2c2.at',
    description='ROS2 package to allow starting and stopping of rosbag recordings via service calls.',
    license='Apache License 2.0',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
          'data_recording = data_recording.data_recording_node:main'
        ],
    },
)
