import os
from glob import glob
from setuptools import setup
from setuptools import find_packages

package_name = 'rov_sim'

setup(
    name=package_name,
    version='0.0.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'), glob(os.path.join('launch', '*launch.[pxy][yma]*'))),
        (os.path.join('share', package_name), glob('urdf/rov.urdf.xml')),
        (os.path.join('share', package_name), glob('urdf/rov_sim.sdf')),
        (os.path.join('share', package_name), glob('urdf/pool.dae')),
        (os.path.join('share', package_name), glob('urdf/rov/*'))
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='James Randall',
    maintainer_email='randallj24@student.jhs.net',
    description='TODO: Package description',
    license='MIT',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'simulation = rov_sim.simulation:main',
            'simulation_thrusters = rov_sim.simulation_thrusters:main'
        ],
    },
)
