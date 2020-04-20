# Data Recording

Recording all data takes up a lot of memory. Sometimes we only need specific topics or would start/stop the logging at a specific event. Therefore, this node can be used to record data depending on config file, which defines which topics are included or excluded. Additionally the recodring can be started/stopped with a ROS service.

Using this package, it is possible to start recording data in 3 ways:
- to record all topics
- to record only included topics
- to record all topics without excluded topics.


## Config files
Config files are in the config folder.
Every config file has declared parameters:
- **output_directory** - path of the folder where you want to save your bag files, **(relativ to home directory)**
- **prefix** - Prepend PREFIX to beginning of bag name before date stamp.
- **recording_mode** - name of the config file for recording data [all, include, exclude]
- **autostart_recording** - whether to automatically start recording. When this parameter is true, the recording will be initially active. [true, false]
- **topics_include** - list of included topics. E.g. /lidar_middle_left/(.*) - all topics with /lidar_middle_left/ are recorded. Regex can be used, standard rosbag behaviour"  
- **topics_exclude** - list of excluded topics
Example configurations can be found in the folder config.


## Run the package
```
roslaunch data_recording data_recording.launch
```
It is recommanded to use the data recorder via include and pass and config file to the data recorder node.
```
<?xml version="1.0"?>
<launch>

    <arg name="config_flie" value="$(find data_recording)/config/config_include.yaml"/>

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