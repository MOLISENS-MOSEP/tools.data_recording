
Recoding all the data takes up a lot of memory. Sometimes we only need data from the specific topics. Therefore, it is possible to start recording data depending on the list of topics that are included or excluded.

Using this package, it is possible to start recording data in 3 ways:
- to record all data (all topics included)
- to record data only from included topics
- to record all data without data from excluded topics list.


You can use the following commands to download and compile package.
```
cd ~/catkin_ws/src
git clone https://gitlab.v2c2.at/vifware/tools/data_recording/-/tree/including_excluding/
cd ..
catkin_make
```

## Config files
Config files are in the config folder.
Every config file has declared parameters:
- **output_directory** - path of the folder where you want to save your bag files
- **prefix** - Prepend PREFIX to beginning of bag name before date stamp.
- **recording_name** - name of the config file for recording data
- **autostart_recording** - whether to automatically start recording. When this parameter is true, the recording will be initially active.
- **topics_include** - list of included topics
- **topics_exclude** - list of excluded topics

## Run the package
Depending on which topics we want to receive data from, different launch files are runed.

If you want ro record all data (all topics included) then run the following command:
```
roslaunch data_recording data_recording.launch
```

In order to record data from specific topics (list of included topics is in config file) run the following command:
```
roslaunch data_recording data_recording_include.launch
```

In order to record data without data from excluded topics list, you need to run following command:
```
roslaunch data_recording data_recording_exclude.launch
```