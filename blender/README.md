# Cybertruck modeling exercise

Extract the ZIP into one folder. Open Blender 4.2 and choose **File → Import → Wavefront (.obj)**. Select **cybertruck.obj**. Leave **cybertruck.mtl** beside it so Blender can find the eight materials. Switch the 3D viewport to **Material Preview** to see the body, glass, lights and tires.

The Outliner contains 14 named surfaces. The body uses six surfaces. Each of the four wheels has a tire and rim. Keep those two pieces on the same wheel link and place its origin at the axle center. In the robot frame, +X points through the white front light bar, +Y points left and +Z points up. The axle direction is +Y.

Use **cybertruck.blend** with Phobos 2.0.2 to inspect the assembled reference at the end of the exercise. The reference contains five physical links with four continuous joints. The vehicle has been scaled to 5.68 m for the exercise. The drive setup, collision shapes and inertial parameters are approximations for simulation. Keep the model credit with each copy. [Model credit](ATTRIBUTION.md)
