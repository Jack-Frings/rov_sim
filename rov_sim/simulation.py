import rclpy
from rclpy.node import Node
import subprocess


class Simulation(Node):
    def __init__(self):
        super().__init__('rov_simulation')

        self.log = self.get_logger()
        self.log.info("Launching Simulation")

        self.world = "/home/jhsrobo/corews/src/rov_sim/assets/simulation.sdf"
        self.world_process = subprocess.Popen(['gz', 'sim', self.world, '-r'])

        self.log.info("Creating ros-gazebo bridges")
        self.bridge_process = subprocess.Popen(['ros2', 'run', 'ros_gz_bridge', 'parameter_bridge',
            '/world/rov_sim/wrench@ros_gz_interfaces/msg/EntityWrench]gz.msgs.EntityWrench'])

        self.pose_bridge_process = subprocess.Popen([
            'ros2', 'run', 'ros_gz_bridge', 'parameter_bridge',
            '/world/rov_sim/dynamic_pose/info@geometry_msgs/msg/PoseArray[gz.msgs.Pose_V'
        ])

        self.camera_bridge_process = subprocess.Popen([
            'ros2', 'run', 'ros_gz_bridge', 'parameter_bridge',
            '/world/rov_sim/model/rov/link/template_link/sensor/camera/image@sensor_msgs/msg/Image[gz.msgs.Image'
        ])



def main(args=None):
    rclpy.init(args=args)
    node = Simulation()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == "__main__":
    main()
