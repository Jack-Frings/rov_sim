rm -rf /home/jhsrobo/corews/src/rov_sim/assets/rov/compiled/rov.urdf /home/jhsrobo/corews/src/rov_sim/assets/rov/compiled/rov.sdf
xacro /home/jhsrobo/corews/src/rov_sim/assets/rov/src/rov.xacro >> /home/jhsrobo/corews/src/rov_sim/assets/rov/compiled/rov.urdf
gz sdf -p /home/jhsrobo/corews/src/rov_sim/assets/rov/compiled/rov.urdf >> /home/jhsrobo/corews/src/rov_sim/assets/rov/compiled/rov.sdf
