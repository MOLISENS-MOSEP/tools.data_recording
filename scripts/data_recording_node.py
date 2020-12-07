#!/usr/bin/env python3

import rospy
import rosnode
from std_srvs.srv import Trigger, TriggerResponse
from std_msgs.msg import Bool

import data_recording 
from data_recording.srv import DataRecording, DataRecordingResponse

import subprocess
from copy import deepcopy

class DataRecorder():

    def __init__(self):

        self.start_recording_service = rospy.Service('/start_recording', Trigger, self.start_recording)
        self.start_recording_prefix_service = rospy.Service('/start_recording_extended', DataRecording, self.start_recording_extended)

        self.stop_recording_service = rospy.Service('/stop_recording', Trigger, self.stop_recording)
        self.state_publisher = rospy.Publisher('/recording_state', Bool, queue_size=1)

        self.output_directory = rospy.get_param('~output_directory', '/media/bagfiles/')
        self.autostart_recording = rospy.get_param('~autostart_recording', True)
        self.prefix_recording = rospy.get_param('~prefix', '')

        topics_include = rospy.get_param('~topics_include', [])
        self.topics_include_str = "|".join(str(x) for x in topics_include)

        topics_exclude = rospy.get_param('~topics_exclude', [])
        self.topics_exclude_str = "|".join(str(x) for x in topics_exclude)

        self.recording_mode = rospy.get_param('~recording_mode', 'all')
        self.compression = rospy.get_param('~compression', 'false')
        self.split_size_mb = rospy.get_param('~split_size_mb', 0)

        self.publish_state_rate = rospy.get_param('~publish_state_rate', 1)

        split = " --split --size 10"
        rospy.loginfo('Data Recorder / Mode: %s / Autostart: %s / Prefix: %s / Path: %s / Compressed: %s / Split: %sMB',
                   self.recording_mode, self.autostart_recording, self.prefix_recording, self.output_directory, self.compression, self.split_size_mb)
        
        # configure recording
        self.command = ['rosrun', 'rosbag', 'record']
        self.command.append('__name:=data_recording_recorder')


        ## activate compression if defined
        if ( self.compression == True):
          self.command.append('-j')  

        ## split rosbag if defined
        if ( self.split_size_mb > 0):
          self.command.append('--split')
          self.command.append('--size=' + str(self.split_size_mb))

        ## define recording mode
        if self.recording_mode == "include":
            if not self.topics_include_str:
                rospy.logerr('Data Recorder / No include topics specified.')
                quit()
            else:
                rospy.loginfo('Data Recorder / Included topics: %s', self.topics_include_str)
                self.command.append('-e')
                self.command.append(self.topics_include_str)
        elif self.recording_mode == "exclude":
            if not self.topics_exclude_str:
                rospy.logerr('Data Recorder / No exlude topics specified.')
                quit()
            else:
                self.command.append('-a')
                rospy.loginfo('Data Recorder / Excluded topics: %s', self.topics_exclude_str)
                self.command.append('-x')
                self.command.append(self.topics_exclude_str)
        else:
                self.command.append('-a')

        rospy.loginfo('Data Recorder / Command: %s', self.command)
        self.process = None
        self.recording = False

        rospy.loginfo('Data Recorder / Started')

        if self.publish_state_rate > 0:
            self.publish_state_timer = \
                rospy.Timer(rospy.Duration(1.0 / self.publish_state_rate), self.publish_state)

        if ( self.autostart_recording ):
            command = deepcopy(self.command)
            command.append('-o') 
            command.append(self.prefix_recording)
            self.process = subprocess.Popen(command, cwd=self.output_directory)
            self.recording = True
            rospy.loginfo('Data Recorder / Start recording, PID %s' % self.process.pid)


    def start_recording(self, req):
        if self.recording:
            rospy.logerr('Data Recorder / Already Recording')
            return TriggerResponse(False, 'Already Recording')

        command = deepcopy(self.command)
        ## add prefix to file if defined
        if ( self.prefix_recording != ''):
          command.append('-o')
          command.append(self.prefix_recording)

        self.process = subprocess.Popen(command, cwd=self.output_directory)
        self.recording = True
        rospy.loginfo('Data Recorder / Start recording, PID %s' % self.process.pid)
        return TriggerResponse(True, 'Started recorder, PID %s' % self.process.pid)

    def start_recording_extended(self, req):
        print(req)
        if self.recording:
            rospy.logerr('Already Recording')
            return DataRecordingResponse(False, 'Already Recording')

        command = deepcopy(self.command)
        ## add prefix to file if defined
        if ( self.prefix_recording != ''):

          prefix_recording = self.prefix_recording + "_" + req.bagname_prefix_extension
          command.append('-o')
          command.append(prefix_recording)

        self.process = subprocess.Popen(command, cwd=self.output_directory)
        self.recording = True
        rospy.loginfo('Data Recorder / Start recording, PID %s' % self.process.pid)
        return DataRecordingResponse(True, 'Started recorder, PID %s' % self.process.pid)
        
    def stop_recording(self, req):
        if not self.recording:
            rospy.logerr('Data Recorder / Not Recording')
            return TriggerResponse(False, 'Not Recording')

        rosnode.kill_nodes([rospy.get_namespace() + '/data_recording_recorder'])

        self.process = None
        self.recording = False

        rospy.loginfo('Data Recorder / Stopped Recording')
        return TriggerResponse(True, 'Stopped Recording')

    def publish_state(self, event=None):
        state = Bool()
        state.data = self.recording
        self.state_publisher.publish(state)


if __name__ == "__main__":
    rospy.init_node('data_recording started!')
    DataRecorder()
    rospy.spin()
