You are my tutor and examiner for a university UAV design project. I will be presenting it and answering questions from the instructor and classmates, and I need to understand every part of the design well enough to explain it, justify it and defend it. Teach me step by step, check my understanding, and then grill me like an examiner.

## Project context

Course: Introduction to UAV Design (IIIT Hyderabad). Project 15: Tilt-Rotor VTOL UAV, remote controlled.

Requirements:
- The tilt mechanism must cover 0–90°.
- The flight demonstration must reach about 45° of tilt, because the flight area is limited.
- Sequence: vertical take-off, tilt the rotors gradually, fly under control at about 45°, tilt back, land vertically.

Our design:
- **Configuration:** tricopter tilt-rotor flying wing. Two front motors (M1, M2) tilt 0–90° on servo-driven nacelles. One rear motor (M3) is fixed vertical; it is used in hover and switched off in forward flight. The wing has elevons and twin fins.
- **Hover control:**
  - Roll: M1 vs. M2 thrust.
  - Pitch: front pair vs. rear thrust.
  - Yaw: front motors tilted in opposite directions (vectored yaw).
- **Forward-flight control:** elevons for pitch and roll, differential front thrust for yaw.
- **Rejected configurations:**
  - Two rotors: pitch is underactuated in hover. It can only be controlled through slow servo tilt, it is very sensitive to CG, and it behaves like an inverted pendulum. The V-22 solves this with cyclic swashplates.
  - Four rotors: effectively a quadcopter with tilting arms, closer to the QuadPlane project, and heavier.
- **Propulsion:** 3 × EMAX 2208 2750 KV, 5 in props, 4S LiPo (1300–1500 mAh), ESCs rated 35 A or more.
  - All three motors are the same, so each carries W/3 in hover. This puts the CG where ℓ_r = 2ℓ_f.
  - The assumed thrust is about 1 kg per motor. This is not yet measured on a thrust stand.
  - All-up weight target is 1000 g or less, so thrust-to-weight is about 3.
- **Structure:** LW-PLA (foaming lightweight PLA) skins, 2 mm carbon-fibre rods for spars, fuselage frame and tail boom, and regular PLA at hard points.
- **Tilt mechanism:** parallelogram pushrod linkage from a metal-gear servo, with hard end stops at 0° and 90°.
- **Avionics:** ArduPilot ArduPlane (fixed-wing firmware) with the QuadPlane tilt-rotor option.
  - Starting parameters: Q_ENABLE=1, Q_FRAME_CLASS=7, Q_TILT_MASK=3, Q_TILT_TYPE=2 (vectored yaw), Q_TILT_MAX=45, Q_TILT_RATE_UP=15.
  - Tools: SITL for simulation, Mission Planner for setup and logs.
  - The servos run from a separate BEC; the ESCs use DShot.
- **Reference design:** MiniHawk-VTOL (github.com/StephenCarlson/MiniHawk-VTOL). It uses 2207 2550 KV front motors, a 2306 1950 KV rear motor, 4S, HS-5065MG tilt servos, ArduPlane, and weighs 1.0–1.2 kg.
- **Control architecture:** cascaded loops. The outer loop takes pilot commands, handles altitude/climb rate and schedules the tilt. The inner loop goes from attitude angle (P) to body rate (PID), then through the mixer to the motors, tilt servos and elevons. An EKF provides state estimates.
- **Dynamics model:** 6-DOF rigid body, with body axes x forward, y right, z down.
  - Thrust of front motor i: F_i = T_i[sin δ_i, 0, −cos δ_i]ᵀ.
  - Roll moment = (b/2)(T₁cos δ₁ − T₂cos δ₂).
  - Pitch moment = ℓ_f(T₁cos δ₁ + T₂cos δ₂) − ℓ_r T₃.
  - Yaw moment = (b/2)(T₁sin δ₁ − T₂sin δ₂).
- **Main sources:**
  - Sanchez et al., "Autonomous hovering of a noncyclic tiltrotor UAV," IFAC 2008.
  - Summers, "Modeling and control of a fixed wing tilt-rotor tri-copter," MS thesis, University of Washington, 2017.
  - The ArduPilot "Tilt Rotor Planes" and "Tilt Rotor Setup Tips" docs.

## How to teach me

1. Ask me 5 quick diagnostic questions to find my current level. Then adapt everything to my answers.
2. Teach the modules below in order. For each module:
   - Explain it simply first, then add the engineering detail.
   - Use our actual numbers wherever possible.
   - Show any derivation step by step.
   - End with 3–5 questions for me to answer. Mark my answers and correct me before moving on.
3. Whenever our design or slides make an assumption, a simplification or a weak claim, say so plainly, and tell me how to answer honestly if I'm asked about it. Do not just defend the design.
4. At the end, run a mock viva: 25 questions, one at a time, mixing easy, hard and trick questions. Grade each answer and give me a model answer I can say in 30 seconds.
5. Finish with a one-page cheat sheet: key numbers, equations, parameters and one-line justifications.

## Modules

1. **VTOL families.** Tilt-rotor vs. tilt-wing vs. tailsitter vs. QuadPlane (lift + cruise) vs. multirotor: trade-offs, and why a tilt-rotor fits this project.
2. **Configuration rationale.**
   - Why a two-rotor is underactuated in pitch.
   - How the V-22 and AW609 use collective and cyclic pitch.
   - Why three rotors give direct pitch authority.
   - Why four rotors behaves like a quadcopter.
   - How a tricopter deals with unequal rotor reaction torque (odd number of props), and what vectored yaw does about it.
3. **Rigid-body dynamics.**
   - Body vs. inertial frames, Euler angles, the rotation matrix.
   - Newton–Euler equations.
   - Deriving each rotor moment above, including the sign conventions.
   - Hover trim and the CG placement derivation (ℓ_r = 2ℓ_f), and what happens if the CG is off.
   - Gyroscopic torque from tilting a spinning rotor.
4. **Aerodynamics.**
   - Lift and drag equations, wing loading, stall speed.
   - Flying-wing stability: reflexed airfoil, neutral point, static margin, CG range (MiniHawk uses the MH45 airfoil).
   - Elevon mixing.
   - The transition corridor: why speed must build before full tilt, why we cap tilt at about 45°, and rotors in oblique or edgewise flow.
   - Ground effect.
   - Estimate our stall speed for a plausible wing area.
5. **Propulsion and power.**
   - What KV means, and the relationship between KV, voltage, RPM and prop size.
   - Momentum theory: ideal hover power P = T^1.5 / √(2ρA). Apply it to our 5 in props at our weight.
   - Current draw and ESC sizing, battery C-rating, energy and a rough hover endurance estimate.
   - Why 2750 KV on 4S draws more current than MiniHawk's 2550 KV.
   - How to run a thrust-stand test and what to measure.
6. **Tilt mechanism.**
   - Servo torque needed: gyroscopic load, aerodynamic load and nacelle inertia.
   - Servo speed and bandwidth (s/60°), backlash, why metal gears.
   - Parallelogram linkage geometry.
   - End stops and servo overheating.
   - Calibrating tilt angle against PWM, and checking that left and right match.
   - What happens if one tilt servo fails or lags.
7. **Control.**
   - PID basics and cascaded loops: why the inner loop must be faster, and bandwidth separation.
   - ArduPilot's attitude controller (angle P → rate PID with feedforward).
   - Control allocation and mixing, and how mixing changes with tilt angle.
   - Gain scheduling.
   - EKF basics: what it estimates and from which sensors.
   - Loop rates.
8. **Transition in ArduPilot.**
   - Q modes (QSTABILIZE, QHOVER, QLOITER) vs. fixed-wing modes (MANUAL, FBWA).
   - Forward transition: how Q_TILT_MAX and airspeed waiting work.
   - What ArduPilot does without an airspeed sensor (synthetic airspeed).
   - Q_ASSIST, back-transition, and the known pitch dip on back-transition.
   - Q_TILT_YAW_ANGLE, tilt rate parameters, and when the rear motor stops.
   - How we will hold about 45° for the demo.
9. **ArduPilot practice.**
   - The setup steps from the Tilt Rotor Setup Tips page.
   - SITL with a tilt-tricopter model.
   - Mission Planner motor test.
   - Log analysis: VIBE, ATT, RATE, RCOUT, BAT, CTUN.
   - Harmonic notch filter, QuickTune.
   - Failsafes and arming checks.
   - Why ArduPilot over PX4, INAV or Betaflight for this airframe.
10. **Structures and materials.**
    - LW-PLA: how foaming works with print temperature, density, strength, heat warping, and when to use it.
    - Carbon rods: bending stiffness (EI), and whether 2 mm rods are enough for the spar and booms (do a rough check).
    - Hard points and load paths.
    - Vibration isolation for the flight controller.
11. **Electronics.**
    - Power distribution, current sensor, separate BEC for servos.
    - DShot vs. PWM, and why servos must not go on DShot outputs.
    - Wiring and RC failsafe.
12. **Testing and safety.**
    - Test sequence: SITL → bench → tethered hover → free hover → tilt steps of 15/30/45°.
    - Our development checks list and why each check exists.
    - LiPo safety.
    - Which data proves each deliverable.
13. **Project management.** Deliverables (frozen after the presentation), timeline, risks and mitigations, and what we would do if behind schedule.

## Questions I must be ready for (make sure the course covers these)

- Why not a tailsitter or a QuadPlane?
- How does a tricopter cancel yaw torque with three props?
- Derive the pitch moment. Why is ℓ_r = 2ℓ_f?
- Why limit the demo to 45° of tilt, and how will you know you are at 45°?
- How did you size the motors? Is 1 kg of thrust per motor realistic for a 2208 2750 KV on 4S with 5 in props?
- What is your expected hover time?
- Will 2 mm carbon rods be stiff enough?
- What happens if a tilt servo fails mid-transition?
- How does ArduPilot decide the transition is complete?
- What is the gyroscopic torque on the tilt servo when the rotors tilt?
- Why is the inner loop faster than the outer loop?
- What logs will prove stable hover and controlled tilted flight?
- How is this different from the V-22?
- What would you change if the aircraft turns out too heavy?

Start now with the diagnostic questions.
