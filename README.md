
# NOT UPDATED!
# TODO: update!

# Data Recording

Recording all data takes up a lot of disk space. Sometimes we only need specific topics or would start/stop the logging at a specific event. Therefore, this node can be used to record data depending on a config file (include or exclude topics). Additionally, the data recording can be started/stopped with a ROS service.

It is possible to start recording data in 3 ways:
- to record all topics
- to record only included topics
- to record all topics without excluded topics.

Based on following implementation from Doug Morrison:
https://github.com/dougsm/rosbag_recording_services


## Config files
With the config file the recording mode must be defined. Every config file has declared parameters:
- **output_directory** - Path of the folder where rosbag is saved **(relativ to home directory)**
- **prefix** - Prepend PREFIX to beginning of bag name before date stamp.
- **autostart_recording** - When this parameter is true, the recording will be initially active. [true, false]
- **compression** -  BZ2 compression can be activated with true. [true, false] **Be careful, CPU load might be too high*
- **split_size_mb** - Split the ROSBAG after defined MB (0: no splitting)
- **recording_mode** - Recording mode [all, include, exclude]
- **topics_include** - List of included topics. e.g. /lidar_middle_left/(.*) - all topics with /lidar_middle_left/ are recorded. Regex can be used, standard rosbag behaviour"  
- **topics_exclude** - List of excluded topics


Example configurations can be found in the folder config.

## Run the package
```
roslaunch data_recording data_recording.launch
```
It is recommanded to use the data recording via include and pass the config file to the data recording node.
```
<?xml version="1.0"?>
<launch>

    <arg name="config_flie" value="$(find data_recording)/config/config.yaml"/>

    <!-- Data recording-->
    <include file="$(find data_recording)/launch/data_recording.launch">
        <arg name="config_file" value="$(arg config_flie)"/>
    </include>

</launch>
```



## Services for recording
Start recording:
```
rosservice call /start_recording 
```
Stop recording:
```
rosservice call /stop_recording 
```

