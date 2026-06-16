from pyniryo import *
import sys
import rospy

observation_pose = PoseObject(
    x=0.25, y=0.0, z=0.25,
    roll=0.0, pitch=1.57, yaw=-0.2,
)
pick = PoseObject(
    x=0.291, y=-0.063, z=0.035,
    roll=-1.425, pitch=1.551, yaw=-1.465,
)
prepick = PoseObject(
    x=-0.034, y=0.245, z=0.261,
    roll=-0.846, pitch=1.530, yaw=2.101,
)
place = PoseObject(
    x=-0.026, y=0.277, z=0.045,
    roll=-2.979, pitch=1.555, yaw=-0.926,
)

n_ip_address = "169.254.200.201" # Robot address
n = NiryoRobot(n_ip_address)
n.calibrate_auto()

n.update_tool()

tool_used = ToolID.VACUUM_PUMP_1

try:
    n.move_pose(observation_pose)
    n.move_pose(prepick)
    n.move_pose(pick)

    n.pull_air_vacuum_pump()

    n.move_pose(prepick)
    n.move_pose(place)
    n.push_air_vacuum_pump()

    n.move_pose(observation_pose)
except Exception as e:
    print("An error occurred:", e)
