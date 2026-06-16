#!/usr/bin/env python
# -*- coding: utf-8 -*-

import cv2
import rospy
from sensor_msgs.msg import Image
from cv_bridge import CvBridge

def main():
    rospy.init_node('video_publisher', anonymous=True)
    image_pub = rospy.Publisher('camera/image_raw', Image, queue_size=10)
    bridge = CvBridge()
    camera = cv2.VideoCapture(0)

    while not rospy.is_shutdown():
        ret, frame = camera.read()
        if ret:
            ros_image = bridge.cv2_to_imgmsg(frame, "bgr8")
            image_pub.publish(ros_image)

    camera.release()

if __name__ == '__main__':
    try:
        main()
    except rospy.ROSInterruptException:
        pass
