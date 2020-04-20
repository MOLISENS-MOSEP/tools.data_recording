#!/usr/bin/env python

import rospy
import rosnode
from std_srvs.srv import Trigger, TriggerResponse

import os
from os.path import expanduser

import subprocess

class DataRecorder():

    def __init__(self):
        self.start_recording_service = rospy.Service('/start_recording', Trigger, self.start_recording)
        self.stop_recording_service = rospy.Service('/stop_recording', Trigger, self.stop_recording)

        self.output_directory = expanduser("~") + rospy.get_param('~output_directory', '/ros/bagfiles/')
        self.autostart_recording = rospy.get_param('~autostart_recording', False)
        self.prefix_recording = rospy.get_param('~prefix', '')

        self.topics_include = rospy.get_param('~topics_include', [])
        self.topics_exclude = rospy.get_param('~topics_exclude', [])
        self.recording_mode = rospy.get_param('~recording_mode', '')

        rospy.loginfo("Recording mode: %s / Autostart: %s / Prefix: %s / Path: %s", self.recording_mode, self.autostart_recording, self.prefix_recording, self.output_directory)

        if self.recording_mode == "include":
            if self.topics_include == []:
                rospy.logerr('No include topics specified.')
                quit()
            else:
                rospy.loginfo("Included topics: %s", self.topics_include) 
                self.command = ['rosrun', 'rosbag', 'record', '-j', '-e'] + self.topics_include  + ['-o', self.prefix_recording , '__name:=data_recording_recorder']
        elif self.recording_mode == "exclude":
            if self.topics_exclude == []:
                rospy.logerr('No exlude topics specified.')
                quit()
            else:
                rospy.loginfo("Excluded topics: %s", self.topics_exclude) 
                self.command = ['rosrun', 'rosbag', 'record', '-j', '-a', '-x'] + self.topics_exclude + ['-o', self.prefix_recording , '__name:=data_recording_recorder']
        else:
            self.command = ['rosrun', 'rosbag', 'record', '-j', '-a', '-o', self.prefix_recording , '__name:=data_recording_recorder']

        self.process = None
        self.recording = False

        rospy.loginfo('Data Recorder Started')
        if ( self.autostart_recording ):
            self.process = subprocess.Popen(self.command, cwd=self.output_directory)
            self.recording = True
            rospy.loginfo('Started recorder, PID %s' % self.process.pid)


    def start_recording(self, req):
        if self.recording:
            rospy.logerr('Already Recording')
            return TriggerResponse(False, 'Already Recording')

        self.process = subprocess.Popen(self.command, cwd=self.output_directory)
        self.recording = True
        rospy.loginfo('Started recorder, PID %s' % self.process.pid)
        return TriggerResponse(True, 'Started recorder, PID %s' % self.process.pid)

    def stop_recording(self, req):
        if not self.recording:
            rospy.logerr('Not Recording')
            return TriggerResponse(False, 'Not Recording')

        rosnode.kill_nodes(['/data_recording_recorder'])

        self.process = None
        self.recording = False

        rospy.loginfo('Stopped Recording')
        return TriggerResponse(True, 'Stopped Recording')


if __name__ == "__main__":
    rospy.init_node('data_recording_node started!')
    DataRecorder()
    rospy.spin()
