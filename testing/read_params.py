#!/usr/bin/env python3
"""Download every parameter from the flight controller into a .param file (close QGroundControl first).

Usage:  python3 read_params.py [output.param]      (port: FC_PORT environment variable, see fc_checks.py)
"""
import os, sys, time
from pymavlink import mavutil

PORT = os.environ.get('FC_PORT', '/dev/serial/by-id/usb-ArduPilot_IronCoreH7_41002E001751343034353336-if00')
out = sys.argv[1] if len(sys.argv) > 1 else time.strftime('params_%Y-%m-%d_%H%M.param')

m = mavutil.mavlink_connection(PORT, baud=115200)
if not m.wait_heartbeat(timeout=10):
    sys.exit('No heartbeat - is the board plugged in and QGroundControl closed?')
m.mav.param_request_list_send(m.target_system, m.target_component)
params, total, last = {}, None, time.time()
while time.time() - last < 5:
    msg = m.recv_match(type='PARAM_VALUE', blocking=True, timeout=1)
    if msg is None:
        continue
    last = time.time()
    total = msg.param_count
    params[msg.param_id] = msg.param_value
    if total and len(params) >= total:
        break
with open(out, 'w') as f:
    for k in sorted(params):
        f.write('%s,%g\n' % (k, params[k]))
print('Saved %d of %s parameters to %s' % (len(params), total, out))
