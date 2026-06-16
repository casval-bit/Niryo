#!/usr/bin/env python
# -*- coding: utf-8 -*-

import rospy
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
import cv2

def image_callback(ros_image):
    bridge = CvBridge()
    frame = bridge.imgmsg_to_cv2(ros_image, desired_encoding="bgr8")
    cv2.imshow("Video Stream", frame)                    #permet d'avoir une fenêtre faisant le rendu vidéo
    cv2.waitKey(1)

def main():
    rospy.init_node('video_subscriber', anonymous=True)
    rospy.Subscriber('camera/image_raw', Image, image_callback)
    rospy.spin()

if __name__ == '__main__':
    main()
