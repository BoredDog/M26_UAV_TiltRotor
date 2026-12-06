#!/usr/bin/env python3
"""Run after every power-up when flying indoors without GPS (close QGroundControl first).

ArduPlane will not arm without a home point ("PreArm: AHRS: waiting for home").
This sends a fixed home point and EKF origin over USB, then prints any remaining pre-arm failures.
"""
import os, sys, time
from pymavlink import mavutil

# Override with the FC_PORT environment variable, e.g. FC_PORT=COM5 on Windows or FC_PORT=/dev/ttyACM0
PORT = os.environ.get('FC_PORT', '/dev/serial/by-id/usb-ArduPilot_IronCoreH7_41002E001751343034353336-if00')
LAT, LON, ALT = 17.4455, 78.3489, 540.0

m = mavutil.mavlink_connection(PORT, baud=115200)
if not m.wait_heartbeat(timeout=10):
    sys.exit('No heartbeat - is the board plugged in and QGroundControl closed?')
m.mav.set_gps_global_origin_send(m.target_system, int(LAT * 1e7), int(LON * 1e7), int(ALT * 1000))
m.mav.command_long_send(m.target_system, m.target_component,
                        mavutil.mavlink.MAV_CMD_DO_SET_HOME, 0, 0, 0, 0, 0, LAT, LON, ALT)
print('Home set. Listening 35 s for remaining pre-arm failures...')
seen = set()
end = time.time() + 35
while time.time() < end:
    msg = m.recv_match(type='STATUSTEXT', blocking=True, timeout=1)
    if msg and msg.text.startswith('PreArm') and msg.text not in seen:
        seen.add(msg.text)
        print('  ' + msg.text)
print('No pre-arm failures - ready to arm.' if not seen else 'Fix the items above before arming.')
