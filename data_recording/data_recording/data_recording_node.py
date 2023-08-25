#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from rclpy.parameter import Parameter

from std_srvs.srv import Trigger
from std_msgs.msg import Bool
from diagnostic_msgs.msg import DiagnosticArray, DiagnosticStatus, KeyValue
from data_recording_msgs.srv import DataRecording

from rclpy.parameter import Parameter

# import atexit
import subprocess
import os
import signal
from copy import deepcopy
from datetime import datetime
from shutil import copyfile
from pathlib import Path


class DataRecorder(Node):
    def __init__(self):
        super().__init__("data_recording")

        self.start_recording_service = self.create_service(
            Trigger, "data_recording/start_recording", self.srv_start_recording
        )

        self.start_recording_prefix_service = self.create_service(
            DataRecording,
            "data_recording/start_recording_extended",
            self.srv_start_recording_extended,
        )

        self.stop_recording_service = self.create_service(
            Trigger, "data_recording/stop_recording", self.srv_stop_recording
        )

        self.diagnostic_publisher = self.create_publisher(
            DiagnosticArray, "diagnostics/data_recording", 1
        )
        self.state_publisher = self.create_publisher(
            Bool, "data_recording/recording_state", 1
        )

        self.declare_parameter("output_directory", "'/home/grisi/MOLISENS/bagfiles'")
        self.declare_parameter("autostart_recording", False)
        self.declare_parameter("prefix", "test")
        self.declare_parameter("topics_include", Parameter.Type.STRING_ARRAY)
        self.declare_parameter("topics_exclude", [""])
        self.declare_parameter("recording_mode", "all")
        self.declare_parameter("split_size_mb", 0)
        self.declare_parameter("storage_format", "mcap")
        self.declare_parameter("timestamp_name", True)
        self.declare_parameter("qos_profile_overrides", False)
        self.declare_parameter("qos_profile_overrides_file", "")
        self.declare_parameter("copy_extra_files_to_bag", False)
        self.declare_parameter("files_to_copy", Parameter.Type.STRING_ARRAY)

        self.storage_format = (self.get_parameter("storage_format").get_parameter_value().string_value)
        self.use_sim_time = (self.get_parameter("use_sim_time").get_parameter_value().bool_value)
        self.output_directory = os.path.expandvars(
            self.get_parameter("output_directory").get_parameter_value().string_value
        )
        self.autostart_recording = (self.get_parameter("autostart_recording").get_parameter_value().bool_value)
        self.prefix_recording = (self.get_parameter("prefix").get_parameter_value().string_value)
        self.timestamp_name = (self.get_parameter("timestamp_name").get_parameter_value().bool_value)
        
        self.qos_profile_overrides = (self.get_parameter("qos_profile_overrides").get_parameter_value().bool_value)
        if self.qos_profile_overrides:
            self.qos_profile_overrides_file = os.path.expandvars(
                self.get_parameter("qos_profile_overrides_file").get_parameter_value().string_value
            )  
                
        self.copy_extra_files_to_bag = (self.get_parameter("copy_extra_files_to_bag").get_parameter_value().bool_value)
        if self.copy_extra_files_to_bag:
            self.files_to_copy = [os.path.expandvars(file) for file in 
                                  self.get_parameter("files_to_copy").get_parameter_value().string_array_value]
            

        self.recording_mode = (self.get_parameter("recording_mode").get_parameter_value().string_value)
        # print(self.recording_mode)
        if self.recording_mode == "include":
            self.topics_include = (self.get_parameter("topics_include").get_parameter_value().string_array_value)
        elif self.recording_mode == "exclude":
            self.topics_exclude = (self.get_parameter("topics_exclude").get_parameter_value().string_array_value)

        self.split_size_mb = (self.get_parameter("split_size_mb").get_parameter_value().integer_value)

        split = " --split --size 10"
        overview_msg = "Data Recorder / Mode: {} / Autostart: {} / Prefix: {} / Path: {} / Split: {}MB".format(
            self.recording_mode,
            self.autostart_recording,
            self.prefix_recording,
            self.output_directory,
            self.split_size_mb,
        )

        if os.path.isdir(self.output_directory) == False:
            # print("Data Recorder / Recording directory not available")
            self.valid_output_directory = False
        else:
            self.valid_output_directory = True

        self.get_logger().info(overview_msg)

        # configure recording
        self.command = ["ros2", "bag", "record", "-s", self.storage_format]
        
        if self.qos_profile_overrides is False:
            self.get_logger().info('Data Recorder / No QoS file defined, using defaults.')
        elif os.path.isfile(self.qos_profile_overrides_file):
            self.get_logger().info(f'Data Recorder / Setting QoS profile from file: {self.qos_profile_overrides_file}')
            self.command.append("--qos-profile-overrides-path")
            self.command.append(self.qos_profile_overrides_file)
        else:
            raise ValueError(f'No such file: {self.qos_profile_overrides_file}')
        
        if self.use_sim_time:
            self.command.append("--use-sim-time")

        ## split rosbag if defined
        if int(self.split_size_mb) > 0:
            self.command.append("--max-bag-size")
            self.command.append(str(self.split_size_mb * 1024 * 1024))

        ## define recording mode
        if self.recording_mode == "include":
            if not self.topics_include:
                self.get_logger().error("Data Recorder / No include topics specified.")
                quit()
            else:
                for topic_include in self.topics_include:
                    self.command.append(topic_include)

        elif self.recording_mode == "exclude":
            if not self.topics_exclude:
                self.get_logger().error("Data Recorder / No exlude topics specified.")
                quit()
                
            self.command.append("-a")
            self.command.append("-x")
            rec_ex = ["(.*)/data_recording(.*)", "(.*)/recording(.*)"]
            
            if len(self.topics_exclude) == 0 or self.topics_exclude == [""]:
                self.get_logger().info(
                    "Data Recorder / No topics excluded/all topics included.")
                self.command.append("|".join(rec_ex))
            else:
                self.get_logger().info(
                    f"Data Recorder / Excluding topics {self.topics_exclude}"
                )
                
                ex = "|".join(self.topics_exclude + rec_ex)

                self.command.append(ex)

        else:
            self.command.append("-a")

        self.get_logger().info("Data Recorder / Command: {}".format(self.command))
        self.process = None
        self.recording = False

        self.get_logger().info("Data Recorder / Started")

        self.publish_state_timer = self.create_timer(1.0, self.publish_status)

        self.sub_start_recording = self.create_subscription(
            Bool, "data_recording/start_recording", self.start_recording_callback, 1
        )
        self.sub_stop_recording = self.create_subscription(
            Bool, "data_recording/stop_recording", self.stop_recording_callback, 1
        )

        if self.autostart_recording:
            command = self.generate_rosbag_prefix(self.command, "")
            self.start_recording_process(command)

    def generate_rosbag_prefix(self, command, extension):
        command_new = deepcopy(command)

        if self.timestamp_name is True:
            now = datetime.now()
            dt_string = now.strftime("_%Y_%m_%d-%H_%M_%S")
        else:
            dt_string = ""

        if self.prefix_recording:
            command_new.append("-o")
            if extension == "":
                self.bag_name = self.prefix_recording + dt_string
            else:
                self.bag_name = self.prefix_recording + "_" + extension + dt_string
            command_new.append(self.bag_name)
            self.get_logger().info("Data Recorder / Bag name: {}".format(self.bag_name))

        return command_new

    def srv_start_recording(self, req, resp):
        if self.recording:
            resp.success = False
            resp.message = "Already Recording"
            return resp

        command = self.generate_rosbag_prefix(self.command, "")
        response = self.start_recording_process(command)
        resp.success = response[0]
        resp.message = response[1]
        return resp

    def srv_start_recording_extended(self, req, resp):

        if self.recording:
            resp.success = False
            resp.message = "Already Recording"
            return resp

        command = self.generate_rosbag_prefix(
            self.command, req.bagname_prefix_extension
        )
        response = self.start_recording_process(command)
        resp.success = response[0]
        resp.message = response[1]
        return resp

    def srv_stop_recording(self, req, resp):
        if not self.recording:
            resp.success = False
            resp.message = "Not Recording"
            return resp

        self.stop_recording()

        resp.success = True
        resp.message = "Stopped Recording"
        return resp

    def start_recording_process(self, command):
        if self.valid_output_directory:
            if self.recording:
                self.get_logger().warn("Data Recorder / Already Recording")
            else:
                self.recording = True
                self.publish_status()
                self.get_logger().info(
                    "Data Recorder / Start recording, command: {}".format(command)
                )
                self.process = subprocess.Popen(command, cwd=self.output_directory)
                self.get_logger().info(
                    "Data Recorder / Start recording, PID {}".format(self.process.pid)
                )
                # if self.copy_extra_files_to_bag is True:
                    # atexit.register(self.copy_metadata)
                    # self.copy_metadata()
            return True, "Started recording, PID {}".format(self.process.pid)

        else:
            self.get_logger().error("Data Recorder / Recording directory not available")
            return False, "Recording directory not available"

    def copy_metadata(self):
        if len(self.files_to_copy) == 0:
            raise ValueError("Parameter copy_extra_files_to_bag was set to True, but no files were given. Set files_to_copy.")
        for src in self.files_to_copy:
            dest = Path(self.output_directory) / self.bag_name / Path(src).name
            self.get_logger().info(f'Data Recorder / Copying file from {src}, to {dest}')
            copyfile(src, dest)

    def stop_recording(self):
        if not self.recording:
            self.get_logger().warn("Data Recorder / Not Recording")
        else:
            if self.copy_extra_files_to_bag is True:
                self.copy_metadata()
            os.kill(self.process.pid, signal.SIGINT)
            self.process = None
            self.recording = False
            self.publish_status()
            self.get_logger().info("Data Recorder / Stopped Recording")

    def publish_status(self, event=None):

        if os.path.isdir(self.output_directory) == False:
            self.valid_output_directory = False
        else:
            self.valid_output_directory = True

        state = Bool()
        state.data = self.recording
        self.state_publisher.publish(state)

        # prepare and publish diagnostic_msg
        diagnostics = DiagnosticArray()
        diagnostics.header.stamp = self.get_clock().now().to_msg()
        diagnostic_status = DiagnosticStatus()
        diagnostic_status.name = "data_recording"
        diagnostic_status.hardware_id = "0"
        diagnostic_value = KeyValue()
        diagnostic_value.key = "Update Time"
        diagnostic_value.value = "1.0"
        diagnostic_status.values.append(deepcopy(diagnostic_value))
        diagnostic_value.key = "Execution Time"
        diagnostic_value.value = "0.0"
        diagnostic_status.values.append(deepcopy(diagnostic_value))

        if self.valid_output_directory == True:
            diagnostic_status.level = DiagnosticStatus.OK
            diagnostic_status.message = "OK"
            diagnostic_value.key = "Recording"
            diagnostic_value.value = str(self.recording)
            diagnostic_status.values.append(deepcopy(diagnostic_value))

            if self.recording:
                diagnostic_value.key = "Directory"
                diagnostic_value.value = self.output_directory
                diagnostic_status.values.append(deepcopy(diagnostic_value))

                diagnostic_value.key = "Information"
                diagnostic_value.value = "Recording directory: " + self.output_directory
                diagnostic_status.values.append(deepcopy(diagnostic_value))
            else:
                diagnostic_value.key = "Directory"
                diagnostic_value.value = "-"
                diagnostic_status.values.append(deepcopy(diagnostic_value))

                diagnostic_value.key = "Information"
                diagnostic_value.value = "Not recording"
                diagnostic_status.values.append(deepcopy(diagnostic_value))

        else:
            diagnostic_status.level = DiagnosticStatus.ERROR
            diagnostic_status.message = "Error"
            diagnostic_value.key = "Information"
            diagnostic_value.value = "Recording directory not available"
            diagnostic_status.values.append(deepcopy(diagnostic_value))

        diagnostics.status.append(diagnostic_status)
        self.diagnostic_publisher.publish(diagnostics)

    def stop_recording_callback(self, msg):
        if msg.data == True:
            self.stop_recording()

    def start_recording_callback(self, msg):
        if msg.data == True:
            command = self.generate_rosbag_prefix(self.command, "")
            self.start_recording_process(command)


def main(args=None):
    rclpy.init(args=args)
    data_recording = DataRecorder()
    rclpy.spin(data_recording)
    rclpy.shutdown()


if __name__ == "__main__":
    main()
