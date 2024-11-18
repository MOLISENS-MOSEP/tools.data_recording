# Data Recording Package - ROS2

Recording all data takes up a lot of disk space. Sometimes we only need specific topics or would start/stop the logging at a specific event. Therefore, this node can be used to record data depending on a config file (include or exclude topics). Additionally, the data recording can be started/stopped with a ROS service.

It is possible to start recording data in 3 ways:
- to record all topics
- to record only included topics
- to record all topics without excluded topics.

Based on following implementation from Doug Morrison:
https://github.com/dougsm/rosbag_recording_services


## Config files
With the config file the recording mode must be defined. Every config file has declared parameters:
- **output_directory** - Path of the folder where rosbag should be saved.
- **autostart_recording** - When this parameter is true, the recording will be initially active. Defaults to false [true, false]
- **prefix** - Prepend PREFIX to beginning of bag name. 
- **timestamp_name** - Wheter to add the current datetime to the bagfile name. Defaults to true. [true, false]
- **split_size_mb** - Split the ROSBAG after defined MB. Defaults to 0 (no splitting).
- **recording_mode** - Recording mode. Defaults to all. [all, include, exclude]
- **topics_include** - List of included topics. e.g. /lidar_middle_left/(.*)' - all topics with /lidar_middle_left/ are recorded. Regex can be used, standard rosbag behaviour"  
- **topics_exclude** - List of excluded topics
- **storage_format** - The rosbag format. Defaults to mcap.
- **qos_profile_overrides** - Wheter or not to use the QoS settings defined in qos_profile_overrides_file. Defaults to false.
- **qos_profile_overrides_file** - Path to the QoS file.
- **copy_extra_files_to_bag** - Wheter or not to copy any additional files to the bagfile folder. Useful for sensor generated config files. Defaults to false.
- **files_to_copy** - List of paths to files to copy.


Example configurations can be found in the folder config.

## Run the package
```
roslaunch data_recording data_recording.launch
```
It is recommanded to use the data recording via include and pass the config file to the data recording node.
Check out `/data_recording/launch/data_recording.launch.py`.



## Services for recording
Start recording:
```
rosservice call /start_recording 
```
Stop recording:
```
rosservice call /stop_recording 
```

