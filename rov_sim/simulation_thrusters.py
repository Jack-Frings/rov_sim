"""
Hey, this is the first draft of the rov simulation for Hydra. In order to make this 
simulation work, I ended up doing some pretty unconventional ros/gazebo stuff 
(you could change that in the future if you want). Right now, I look at the pose of
the ROV and the thruster input and rotate the resulting force based on the pose of
the ROV. 

- Written by Jack Frings '26
"""
import rclpy 
from rclpy.node import Node 
from geometry_msgs.msg import Twist, PoseArray
from ros_gz_interfaces.msg import EntityWrench
import numpy as np 
from scipy.spatial.transform import Rotation

class SimulationThrusters(Node):
    def __init__(self):
        super().__init__('simulation_thrusters') 

        self.log = self.get_logger()
        self.log.info('Initializing thrusters')

        self.clock = self.get_clock()
        
        self.rov_pub = self.create_publisher(EntityWrench, '/world/rov_sim/wrench', 10)
        self.vector_sub = self.create_subscription(Twist, 'cmd_vel', self.vector_callback, 10)
        self.pose_sub = self.create_subscription(PoseArray, '/world/rov_sim/dynamic_pose/info', self.pose_callback, 10)
        
        # Damping timer - apply damping forces continuously
        self.damping_timer = self.create_timer(0.01, self.apply_damping)  # 100 Hz
        
        self.rov_quaternion = [0, 0, 0, 1]
        self.linear_scalar = 20
        self.angular_scalar = 0.5
        
        # Damping coefficients (tune these values)
        self.linear_damping = 50.0   # Linear velocity damping
        self.angular_damping = 1.0  # Angular velocity damping
        
        # For velocity calculation
        self.prev_pose = None
        self.prev_time = None
        self.current_pose = None
        
        # Store current thruster commands
        self.current_thrust = EntityWrench()
        self.current_thrust.entity.name = 'rov'
        self.current_thrust.entity.type = 2
        
        self.log.info(f'Damping enabled - Linear: {self.linear_damping}, Angular: {self.angular_damping}')
   
    # Retrieves position as quaternion
    # What is a quaternion: https://www.youtube.com/watch?v=zjMuIxRvygQ&t=59s
    def pose_callback(self, msg):
        if len(msg.poses) > 0:
            self.current_pose = msg.poses[0]
            orientation = self.current_pose.orientation
            self.rov_quaternion = [orientation.x, orientation.y, orientation.z, orientation.w]
    
    def apply_damping(self):
        if self.current_pose is None or self.prev_pose is None or self.prev_time is None:
            self.prev_pose = self.current_pose
            self.prev_time = self.clock.now()
            return
        
        current_time = self.clock.now()
        dt = (current_time - self.prev_time).nanoseconds / 1e9
        
        if dt <= 0:
            return
        
        # Calculate linear velocity
        vx = (self.current_pose.position.x - self.prev_pose.position.x) / dt
        vy = (self.current_pose.position.y - self.prev_pose.position.y) / dt
        vz = (self.current_pose.position.z - self.prev_pose.position.z) / dt
        
        # Calculate angular velocity (approximation from quaternion changes)
        q = self.current_pose.orientation
        pq = self.prev_pose.orientation
        wx = (q.x - pq.x) / dt
        wy = (q.y - pq.y) / dt
        wz = (q.z - pq.z) / dt
        
        # Create damping wrench (opposite to velocity)
        damping_msg = EntityWrench()
        damping_msg.entity.name = 'rov'
        damping_msg.entity.type = 2
        
        # Apply damping forces (opposing velocity)
        damping_msg.wrench.force.x = -self.linear_damping * vx
        damping_msg.wrench.force.y = -self.linear_damping * vy
        damping_msg.wrench.force.z = -self.linear_damping * vz
        
        # Apply damping torques (opposing angular velocity)
        damping_msg.wrench.torque.x = -self.angular_damping * wx * 3
        damping_msg.wrench.torque.y = -self.angular_damping * wy * 3
        damping_msg.wrench.torque.z = -self.angular_damping * wz
        
        # Publish damping wrench
        self.rov_pub.publish(damping_msg)
        
        # Update previous values
        self.prev_pose = self.current_pose
        self.prev_time = current_time
    
    def vector_callback(self, msg):
        """
        Handle thruster commands from cmd_vel.
        """
        rov_msg = EntityWrench() 
        rov_msg.entity.name = 'rov' 
        rov_msg.entity.type = 2  # Specifying that the rov is a model
        
        corrected_forces = np.array([msg.linear.x*self.linear_scalar,
                                     msg.linear.y*self.linear_scalar,
                                     msg.linear.z*self.linear_scalar])
        rotation = Rotation.from_quat(self.rov_quaternion)
        corrected_forces = rotation.apply(corrected_forces)
        
        rov_msg.wrench.force.x = float(corrected_forces[0])
        rov_msg.wrench.force.y = float(corrected_forces[1])
        rov_msg.wrench.force.z = float(corrected_forces[2])
        
        # Angulars are constant no matter what orientation
        rov_msg.wrench.torque.x = msg.angular.x * self.angular_scalar
        rov_msg.wrench.torque.y = msg.angular.y * self.angular_scalar
        rov_msg.wrench.torque.z = msg.angular.z * self.angular_scalar
        
        # Store current thrust for reference
        self.current_thrust = rov_msg
        
        self.rov_pub.publish(rov_msg) 

def main(args=None):
    rclpy.init(args=args)
    
    node = SimulationThrusters()
    rclpy.spin(node)
    node.destroy_node() 
    rclpy.shutdown()

if __name__ == "__main__":
    main()
