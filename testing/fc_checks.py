#!/usr/bin/env python3
"""Guided pre-hover checks for the MiniHawk tilt-rotor (ArduPlane, tri, vectored yaw).

Phases (run in order, or pick with --phase):
  A  Orientation, sticks, elevons           (disarmed, QSTABILIZE, props may stay on)
  C  Motor wiring: which motor is on which  (PROPS OFF, script spins one motor at a time at 8 %)
  B  Controller response + tilt servos      (PROPS OFF, YOU arm with the transmitter in QSTABILIZE)

Which output does what is read from the board (SERVOn_FUNCTION), so it tests the wiring as it is now.
Nothing here changes parameters. Results go to fc_checks_results.json.
"""
import argparse, json, math, os, sys, threading, time
from pymavlink import mavutil

# Override with the FC_PORT environment variable, e.g. FC_PORT=COM5 on Windows or FC_PORT=/dev/ttyACM0
PORT = os.environ.get('FC_PORT', '/dev/serial/by-id/usb-ArduPilot_IronCoreH7_41002E001751343034353336-if00')
FUNC_NAMES = {33: 'motor1 (right front)', 34: 'motor2 (left front)', 36: 'motor4 (rear)',
              75: 'left tilt', 76: 'right tilt', 77: 'left elevon', 78: 'right elevon'}
PHYS = {33: 'rf', 34: 'lf', 36: 'r'}      # which physical motor each motor function must drive
OUT = {}                                  # function -> output number, filled from the board
results = {}


class Link:
    def __init__(self):
        self.m = mavutil.mavlink_connection(PORT, baud=115200)
        if not self.m.wait_heartbeat(timeout=10):
            sys.exit('No heartbeat from the board. Is QGroundControl still connected?')
        self.samples = []
        self.state = {}
        self.params = {}
        self.acks = []
        self.lock = threading.Lock()
        threading.Thread(target=self._reader, daemon=True).start()
        self.m.mav.request_data_stream_send(self.m.target_system, self.m.target_component,
                                            mavutil.mavlink.MAV_DATA_STREAM_ALL, 20, 1)
        want = ['SERVO%d_%s' % (i, k) for i in range(1, 9) for k in ('FUNCTION', 'REVERSED', 'MIN', 'MAX', 'TRIM')]
        for attempt in range(3):
            for n in want:
                if n not in self.params:
                    self.m.mav.param_request_read_send(self.m.target_system, self.m.target_component, n.encode(), -1)
                    time.sleep(0.02)
            time.sleep(1.5)
            if all(n in self.params for n in want):
                break
        time.sleep(0.5)

    def _reader(self):
        while True:
            try:
                msg = self.m.recv_match(blocking=True, timeout=1)
            except Exception:
                continue
            if msg is None:
                continue
            t = msg.get_type()
            with self.lock:
                if t == 'ATTITUDE':
                    self.state.update(roll=math.degrees(msg.roll), pitch=math.degrees(msg.pitch),
                                      yaw=math.degrees(msg.yaw))
                elif t == 'SERVO_OUTPUT_RAW':
                    for i in range(1, 9):
                        self.state['o%d' % i] = getattr(msg, 'servo%d_raw' % i)
                elif t == 'RC_CHANNELS':
                    for i in range(1, 9):
                        self.state['rc%d' % i] = getattr(msg, 'chan%d_raw' % i)
                elif t == 'HEARTBEAT' and msg.type != mavutil.mavlink.MAV_TYPE_GCS:
                    self.state['armed'] = bool(msg.base_mode & mavutil.mavlink.MAV_MODE_FLAG_SAFETY_ARMED)
                    self.state['mode'] = self.m.flightmode
                elif t == 'PARAM_VALUE':
                    self.params[msg.param_id] = msg.param_value
                    continue
                elif t == 'COMMAND_ACK':
                    self.acks.append(msg)
                    continue
                elif t == 'STATUSTEXT':
                    if not msg.text.startswith('PreArm'):
                        print('   [FC] ' + msg.text)
                    self.state['last_text'] = msg.text
                    continue
                else:
                    continue
                self.samples.append((time.time(), dict(self.state)))

    def record(self, dur):
        t0 = time.time()
        time.sleep(dur)
        with self.lock:
            win = [s for (t, s) in self.samples if t >= t0]
        avg = {}
        for k in set().union(*[w.keys() for w in win]) if win else ():
            vals = [w[k] for w in win if isinstance(w.get(k), (int, float)) and not isinstance(w.get(k), bool)]
            if vals:
                avg[k] = sum(vals) / len(vals)
            else:
                avg[k] = win[-1].get(k)
        return avg

    def now(self):
        with self.lock:
            return dict(self.state)


def ask(prompt):
    try:
        return input(prompt).strip()
    except EOFError:
        sys.exit(1)


def verdict(name, ok, detail):
    print('   -> %s  %s' % ('PASS' if ok else 'FAIL', detail))
    results[name] = {'ok': ok, 'detail': detail}


def step(L, text, dur=2.0):
    ask('\n>> %s\n   Hold it there, then press Enter (keep holding ~%.0f s)... ' % (text, dur))
    r = L.record(dur)
    print('   recorded.')
    return r


def o(r, func):
    """Average PWM of the output that has this function."""
    return r.get('o%d' % OUT[func], 0) if func in OUT else 0


HOME = (17.4455, 78.3489, 540.0)   # fixed reference point; no GPS indoors, ArduPlane only needs one to arm


def set_home(L):
    """Without GPS, ArduPlane refuses to arm ('AHRS: waiting for home'). Give it a fixed home + EKF origin."""
    lat, lon, alt = HOME
    L.m.mav.set_gps_global_origin_send(L.m.target_system, int(lat * 1e7), int(lon * 1e7), int(alt * 1000))
    L.m.mav.command_long_send(L.m.target_system, L.m.target_component,
                              mavutil.mavlink.MAV_CMD_DO_SET_HOME, 0, 0, 0, 0, 0, lat, lon, alt)
    time.sleep(1)
    print('   home point set (needed after every power-up when flying without GPS)')


def angdiff(a, b):
    d = a - b
    while d > 180: d -= 360
    while d < -180: d += 360
    return d


def show_mapping(L):
    print('\nOutputs as configured on the board:')
    OUT.clear()
    for i in range(1, 9):
        f = int(L.params.get('SERVO%d_FUNCTION' % i, -1))
        rev = int(L.params.get('SERVO%d_REVERSED' % i, 0))
        if f in FUNC_NAMES:
            OUT[f] = i
        print('  out%d  function %-3s %-22s reversed=%d  min/trim/max %s/%s/%s' % (
            i, f, FUNC_NAMES.get(f, ''), rev,
            int(L.params.get('SERVO%d_MIN' % i, 0)), int(L.params.get('SERVO%d_TRIM' % i, 0)),
            int(L.params.get('SERVO%d_MAX' % i, 0))))
    missing = [FUNC_NAMES[f] for f in FUNC_NAMES if f not in OUT]
    results['mapping'] = {'ok': not missing, 'detail': {FUNC_NAMES[f]: 'out%d' % OUT[f] for f in OUT}}
    if missing:
        print('  MISSING: ' + ', '.join(missing))


# ---------------------------------------------------------------- Phase A
def phase_a(L):
    print('\n=== PHASE A: orientation, sticks, elevons (disarmed) ===')
    print('Battery in, transmitter ON, mode switch on QSTABILIZE, sticks centred, throttle low.')
    print('"Left"/"right" always means as seen from BEHIND the aircraft, nose pointing away from you.')
    while True:
        s = L.now()
        print('   board says: mode=%s armed=%s throttle RC3=%s' % (s.get('mode'), s.get('armed'), s.get('rc3')))
        if s.get('mode') == 'QSTABILIZE':
            break
        if ask('   Not in QSTABILIZE yet. Plug in the battery, switch the transmitter on, mode switch to '
               'QSTABILIZE, then press Enter (or type skip): ').lower() == 'skip':
            print('   WARNING: continuing outside QSTABILIZE - elevon results may not mean much.')
            break

    base = step(L, 'Hold the aircraft LEVEL (as it would sit in hover).')
    print('   level reading: roll %.1f  pitch %.1f' % (base['roll'], base['pitch']))
    verdict('A_level', abs(base['roll']) < 5 and abs(base['pitch']) < 8,
            'roll %.1f pitch %.1f when you hold it level' % (base['roll'], base['pitch']))

    r = step(L, 'Tilt it RIGHT wing DOWN by ~30 deg.')
    d = r['roll'] - base['roll']
    verdict('A_roll_right', d > 15, 'roll changed %+.1f deg (should be about +30)' % d)
    up = ask('   While it is tilted: which elevon is UP now? (l / r / both / none): ').lower()
    verdict('A_elevon_rightwingdown', up == 'l', 'you saw %s up (should be LEFT up, right down: it tries to roll back)' % up)

    r = step(L, 'Now LEFT wing DOWN by ~30 deg.')
    d = r['roll'] - base['roll']
    verdict('A_roll_left', d < -15, 'roll changed %+.1f deg (should be about -30)' % d)

    r = step(L, 'Level wings, NOSE DOWN by ~30 deg.')
    d = r['pitch'] - base['pitch']
    verdict('A_pitch_down', d < -15, 'pitch changed %+.1f deg (should be about -30)' % d)
    up = ask('   While nose down: which elevons are UP? (l / r / both / none): ').lower()
    verdict('A_elevon_nosedown', up == 'both', 'you saw %s up (should be BOTH up: it tries to pitch back up)' % up)

    r = step(L, 'NOSE UP by ~30 deg.')
    d = r['pitch'] - base['pitch']
    verdict('A_pitch_up', d > 15, 'pitch changed %+.1f deg (should be about +30)' % d)

    b2 = step(L, 'Hold LEVEL again.')
    r = step(L, 'Keep it level and ROTATE the nose 90 deg to the RIGHT (clockwise seen from above).', 3)
    d = angdiff(r['yaw'], b2['yaw'])
    verdict('A_yaw_right', 50 < d < 130, 'heading changed %+.0f deg (should be about +90; gyro yaw sign)' % d)

    print('\n--- sticks (aircraft resting level on the floor/table) ---')
    c = step(L, 'All sticks CENTRED, throttle LOW.', 1.5)
    nac = ask('   Look at the nacelles: are BOTH motors pointing straight UP right now? (y / n, say which if not): ')
    results['A_nacelles_disarmed'] = {'ok': None, 'detail': nac}

    r = step(L, 'ROLL stick full RIGHT and hold.', 1.5)
    verdict('A_rc_roll', r['rc1'] - c['rc1'] > 200, 'RC1 %d -> %d (should go UP)' % (c['rc1'], r['rc1']))
    up = ask('   Which elevon is UP? (l / r / both / none): ').lower()
    verdict('A_elevon_stick_roll', up == 'r', 'you saw %s up (should be RIGHT up, left down)' % up)
    results['A_elevon_stick_roll']['pwm'] = 'L %+d  R %+d' % (o(r, 77) - o(c, 77), o(r, 78) - o(c, 78))

    r = step(L, 'Centre roll. PITCH stick full BACK (towards you = nose up) and hold.', 1.5)
    print('   RC2 %d -> %d' % (c['rc2'], r['rc2']))
    up = ask('   Which elevons are UP? (l / r / both / none): ').lower()
    verdict('A_elevon_stick_pitch', up == 'both', 'you saw %s up (should be BOTH up)' % up)
    results['A_elevon_stick_pitch']['pwm'] = 'L %+d  R %+d   RC2 %d->%d' % (
        o(r, 77) - o(c, 77), o(r, 78) - o(c, 78), c['rc2'], r['rc2'])

    r = step(L, 'Centre pitch. YAW stick full RIGHT and hold.', 1.5)
    verdict('A_rc_yaw', r['rc4'] - c['rc4'] > 200, 'RC4 %d -> %d (should go UP)' % (c['rc4'], r['rc4']))
    r = step(L, 'Centre yaw. THROTTLE stick full UP (disarmed, nothing will spin).', 1.5)
    verdict('A_rc_thr', r['rc3'] - c['rc3'] > 300, 'RC3 %d -> %d (should go UP)' % (c['rc3'], r['rc3']))
    print('   switches: RC5 %d (mode)  RC6 %d  RC7 %d (motor e-stop, low=run)  RC8 %d'
          % (c['rc5'], c['rc6'], c['rc7'], c['rc8']))
    results['A_switches'] = {k: c.get(k) for k in ('rc5', 'rc6', 'rc7', 'rc8')}


# ---------------------------------------------------------------- Phase C
def phase_c(L):
    print('\n=== PHASE C: motor wiring (PROPS OFF) ===')
    if ask('Are ALL THREE PROPS REMOVED and is the battery plugged in? Type PROPS OFF: ') != 'PROPS OFF':
        print('Skipped phase C.'); return
    if L.now().get('armed'):
        print('Aircraft is armed - disarm first. Skipping.'); return
    motor_outs = {OUT[f]: f for f in (33, 34, 36) if f in OUT}
    for seq in (1, 2, 3, 4):
        if ask('\n>> Motor test %d of 4 spins ONE motor at 8%% for 2 s. Stand clear, type go (or s to skip): ' % seq) != 'go':
            print('   skipped.'); continue
        L.acks.clear()
        L.m.mav.command_long_send(L.m.target_system, L.m.target_component,
                                  mavutil.mavlink.MAV_CMD_DO_MOTOR_TEST, 0, seq, 0, 8, 2, 0, 0, 0)
        t0 = time.time(); peak = {}
        while time.time() - t0 < 3.0:
            s = L.now()
            for out in motor_outs:
                peak[out] = max(peak.get(out, 0), s.get('o%d' % out, 0))
            time.sleep(0.05)
        ack = [a for a in L.acks if a.command == mavutil.mavlink.MAV_CMD_DO_MOTOR_TEST]
        res = ack[0].result if ack else 'no ack'
        live = [out for out in peak if peak[out] > 1030]
        print('   FC ack: %s   motor output(s) driven: %s' % (res, ['out%d' % x for x in live] or 'none'))
        if res not in (0, 'no ack') and not live:
            print('   FC refused the test (%s). Last FC message: %s' % (res, L.now().get('last_text')))
        who = ask('   Which motor physically spun? (rf = right front, lf = left front, r = rear, none): ').lower()
        if len(live) == 1:
            f = motor_outs[live[0]]
            verdict('C_test%d' % seq, who == PHYS[f], 'out%d (%s) drove the %s motor' % (live[0], FUNC_NAMES[f], who))
        elif not live and who == 'none':
            results['C_test%d' % seq] = {'ok': None, 'detail': 'no motor output driven (not a motor slot for a tri)'}
            print('   (no motor for this slot - fine)')
        else:
            verdict('C_test%d' % seq, False, 'outputs %s driven, %s spun - unclear' % (live, who))


# ---------------------------------------------------------------- Phase B
def phase_b(L):
    print('\n=== PHASE B: controller response + tilt servos (PROPS OFF, armed) ===')
    if ask('Are ALL THREE PROPS REMOVED? Type PROPS OFF: ') != 'PROPS OFF':
        print('Skipped phase B.'); return
    set_home(L)
    print('Mode switch to QSTABILIZE. Arm with the transmitter, raise throttle to ~30-40 %, keep it there.')
    print('Move the aircraft BRISKLY for each step and bring it back level between steps.')
    ask('Press Enter once armed with throttle ~30-40 %... ')
    s = L.now()
    print('   armed=%s mode=%s RC3=%s' % (s.get('armed'), s.get('mode'), s.get('rc3')))
    if not s.get('armed'):
        print('   Not armed. Last FC message: %s. Stopping phase B.' % s.get('last_text')); return
    if s.get('mode') != 'QSTABILIZE':
        print('   WARNING: mode is %s, not QSTABILIZE.' % s.get('mode'))

    base = step(L, 'Hold LEVEL, sticks centred (throttle where it is).', 1.5)
    lvl = {FUNC_NAMES[f]: int(o(base, f)) for f in OUT}
    print('   level outputs:', lvl)
    results['B_level'] = {'ok': None, 'detail': lvl}
    ang = ask('   Phone inclinometer on each nacelle: type "left right" angle from horizontal (e.g. "90 88"), or Enter: ')
    results['B_nacelle_angles'] = ang

    def rdiff(r):   # + = left motor working harder than right
        return (o(r, 34) - o(r, 33)) - (o(base, 34) - o(base, 33))

    def pdiff(r):   # + = fronts harder than rear
        return ((o(r, 33) + o(r, 34)) / 2 - o(r, 36)) - ((o(base, 33) + o(base, 34)) / 2 - o(base, 36))

    r = step(L, 'Push the LEFT wing DOWN ~30 deg.', 1.5)
    verdict('B_left_down', rdiff(r) > 40, 'left-minus-right motor %+d us (should be strongly +)' % rdiff(r))
    step(L, 'Back to LEVEL.', 1.0)
    r = step(L, 'Push the RIGHT wing DOWN ~30 deg.', 1.5)
    verdict('B_right_down', rdiff(r) < -40, 'left-minus-right motor %+d us (should be strongly -)' % rdiff(r))
    step(L, 'Back to LEVEL.', 1.0)
    r = step(L, 'Push the NOSE DOWN ~30 deg.', 1.5)
    verdict('B_nose_down', pdiff(r) > 40, 'front-minus-rear motor %+d us (should be strongly +)' % pdiff(r))
    step(L, 'Back to LEVEL.', 1.0)
    r = step(L, 'Push the TAIL DOWN (nose up) ~30 deg.', 1.5)
    verdict('B_tail_down', pdiff(r) < -40, 'front-minus-rear motor %+d us (should be strongly -)' % pdiff(r))
    step(L, 'Back to LEVEL.', 1.0)

    r = step(L, 'Keep level and TWIST the nose ~45 deg to the RIGHT, hold it there.', 1.5)
    see = ask('   Which nacelle tilted FORWARD? (l / r / both / none): ').lower()
    verdict('B_twist_right', see == 'r', 'you saw %s forward (should be RIGHT forward, left back); tilt pwm L %+d R %+d'
            % (see, o(r, 75) - o(base, 75), o(r, 76) - o(base, 76)))
    step(L, 'Back to the original heading, LEVEL.', 1.0)

    print('\n--- sticks (keep it level on the floor/table now) ---')
    base = step(L, 'Level, sticks centred.', 1.5)
    r = step(L, 'ROLL stick RIGHT (about half).', 1.5)
    verdict('B_stick_roll', rdiff(r) > 30, 'left-minus-right motor %+d us (should be +)' % rdiff(r))
    step(L, 'Centre the stick.', 1.0)
    r = step(L, 'PITCH stick BACK (about half, nose-up command).', 1.5)
    verdict('B_stick_pitch', pdiff(r) > 30, 'front-minus-rear motor %+d us (should be +)' % pdiff(r))
    step(L, 'Centre the stick.', 1.0)
    r = step(L, 'YAW stick RIGHT (about half), hold.', 1.5)
    see = ask('   Which nacelle tilted FORWARD? (l / r / both / none): ').lower()
    verdict('B_stick_yaw', see == 'l', 'you saw %s forward (should be LEFT forward, right back); tilt pwm L %+d R %+d'
            % (see, o(r, 75) - o(base, 75), o(r, 76) - o(base, 76)))
    step(L, 'Centre the stick.', 1.0)
    print('\nDone. Lower the throttle and DISARM now.')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--phase', default='ACB', help='which phases to run, e.g. A, C, B or ACB')
    a = ap.parse_args()
    print('Connecting to the flight controller (close QGroundControl first)...')
    L = Link()
    s = L.now()
    print('Connected. mode=%s armed=%s' % (s.get('mode'), s.get('armed')))
    show_mapping(L)
    try:
        for p in a.phase.upper():
            {'A': phase_a, 'B': phase_b, 'C': phase_c}[p](L)
    except KeyboardInterrupt:
        print('\nStopped early.')
    finally:
        with open('fc_checks_results.json', 'w') as f:
            json.dump(results, f, indent=1, default=str)
        print('\n=== SUMMARY ===')
        for k, v in results.items():
            if isinstance(v, dict) and v.get('ok') is not None:
                print('%-26s %s  %s' % (k, 'PASS' if v['ok'] else 'FAIL', v['detail']))
        print('\nSaved fc_checks_results.json - tell Claude you are done.')


if __name__ == '__main__':
    main()
