# Research Brief: Small Tricopter Tilt-Rotor VTOL (Project 15)

Mode: ARS deep-research, quick. Date: 26 Oct 2026.
Question: what does published and practitioner evidence say about two- vs three-rotor tilt-rotors, about component and material choices, the tilt mechanism, the transition, and what to keep checking during development, for a ~1 kg ArduPlane tilt-rotor?

## 1. Two rotors vs three rotors
- Full-scale tilt-rotors (V-22) control pitch with a swashplate and yaw with differential rotor tilt. That mechanism is complex and expensive to maintain [1].
- A mini tilt-rotor without a swashplate has to stabilise itself with rotor tilt alone. Sanchez et al. needed a dedicated Newton–Euler model and a nonlinear bounded controller just to hover [1].
- Builder reports on the PX4 and ArduPilot forums describe weak or uncorrelated pitch response on bicopter tilt-rotors (practitioner evidence only, not peer reviewed) [7].
- ArduPilot supports a tilt-tricopter with vectored yaw natively: Q_TILT_MASK=3, Q_TILT_TYPE=2. No rear tilt servo is needed [3].
- Summers (UW thesis) modelled and controlled a fixed-wing tilt-rotor tri-copter with separate hover, transition and forward-flight controllers (LQR, integral action, gain scheduling, PID) [2].

## 2. Components and materials seen in similar builds
- MiniHawk-VTOL (~1–1.2 kg): 2207/2306 motors with 5–6 in props on 4S, 1300–1500 mAh, 40 A ESCs, HS-5065MG tilt servos, ArduPlane [5].
- LW-PLA wings with carbon tubes as spars and tail boom are a common pattern. Known issues are oozing during printing (vase mode helps) and warping in the sun [6].

## 3. Tilt mechanism practice (ArduPilot tilt-rotor tips) [3]
- Centre the servos at 1500 µs and fit the linkage so travel either side is equal. Start with endpoints at 1300/1700.
- If end stops are used, the motor should rest on the stop with slight torque. Too much torque overheats the servo; too little lets the motor bounce.
- Left and right nacelles must match exactly. Misalignment creates a roll force in forward flight that can exceed aileron authority.

## 4. Transition
- Q_TILT_MAX is the tilt angle held while waiting for transition airspeed. ArduPilot says 45° suits most tilt-rotors, which matches the 45° demo requirement [3].
- Start with slow tilt rates (~15°/s) [3]. Test MANUAL↔QSTABILIZE transitions on the ground first [3].
- MiniHawk reports a nose dip and then a sharp pull-up on the back-transition in auto modes [5].

## 5. Recurring checks
- Tilt alignment, endpoints, servo reversal and motor direction after any change [3].
- Vibration levels and harmonic-notch setup before tuning the D gains [4].
- LW-PLA heat warping, so do not leave the aircraft in the sun [6].

## Limitations
This is a quick-mode brief. Only [1] and [2] are peer-reviewed or academic. [3]–[6] are official documentation or practitioner sources. The bicopter forum reports [7] are anecdotal.

## Sources
1. Sanchez, A., Escareño, J., Garcia, O., & Lozano, R. (2008). Autonomous hovering of a noncyclic tiltrotor UAV: Modeling, control and implementation. *Proc. 17th IFAC World Congress*, Seoul. https://skoge.folk.ntnu.no/prost/proceedings/ifac2008/data/papers/3881.pdf
2. Summers, A. W. (2017). *Modeling and control of a fixed wing tilt-rotor tri-copter* (Master's thesis, University of Washington). https://digital.lib.washington.edu/researchworks/items/ce2bab5e-47eb-4b66-adfc-f4e5b35020a2
3. ArduPilot. Tilt Rotor Planes; Tilt Rotor Setup Tips. https://ardupilot.org/plane/docs/guide-tilt-rotor.html, https://ardupilot.org/plane/docs/tilt-rotor-tips.html
4. ArduPilot. QuadPlane VTOL Tuning Overview. https://ardupilot.org/plane/docs/quadplane-vtol-tuning.html
5. Carlson, S. MiniHawk-VTOL. https://github.com/StephenCarlson/MiniHawk-VTOL
6. Hackaday (2022). Optimising a RC tilt rotor VTOL. https://hackaday.com/2022/08/22/optimising-a-rc-tilt-rotor-vtol/
7. PX4 forum: Control problem with the pitch axis of a tiltrotor VTOL. https://discuss.px4.io/t/control-problem-with-the-pitch-axis-of-a-tiltrotor-vtol/40586

AI disclosure: sources were found and summarised with AI-assisted tools. The team should read [1]–[3] before presenting.
