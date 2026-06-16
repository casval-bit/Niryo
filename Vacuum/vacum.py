from pyniryo import *
import sys
import rospy
#import time

try:
    robot_ip_address = "169.254.200.200" # Robot address
    robot = NiryoRobot(robot_ip_address)
    robot.calibrate_auto()
except Exception as e:
    print("Fail to connect")
    exit()

rospy.init_node('niryo_blockly_interpreted_code')
n = NiryoRosWrapper()

n.calibrate_auto()

try:
   n.pull_air_vacuum_pump()
   #time.sleep(2)
   n.push_air_vacuum_pump()

except NiryoRosWrapperException as e:
   sys.stderr.write(str(e))
