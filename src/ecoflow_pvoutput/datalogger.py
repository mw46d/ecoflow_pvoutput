#!/usr/bin/env python3

import re
import signal
import sys
import time

import ecoflow_pvoutput.helper as hlp
import ecoflow_pvoutput.config as cfg

logger = None

def signalHandler(sig = 0, stack = None):
    if logger:
        logger.info('Stop PVOutput datalogger')
    sys.exit(0)

def main():
    hlp.setup_logging(cfg.log_file)
    logger = hlp.logging.getLogger(__name__)
    logger.info('Start PVOutput datalogger')

    for sig in set(signal.Signals) - { signal.SIGKILL, signal.SIGSTOP }:
        signal.signal(sig, signalHandler)

    temp = 0.0
    lpvSOC = -1.0

    db = hlp.Db(cfg.sqlite_file)

    while True:
        try:
            ef = hlp.getEFData(cfg.EF_collector_IP, cfg.EF_collector_port, cfg.EF_inverter_regex)
            wf = hlp.getWFData(cfg.WF_collector_IP, cfg.WF_collector_port)
            if wf != False and len(wf) > 0:
                for l in wf:
                    a = l.split(' ')
                    if 'wf_device_outTemp_c' in a[0]:
                        temp = float(a[-1])

            if ef != False and len(ef) > 0:
                for l in ef:
                    a = l.split(' ')
                    if 'ecoflow_pow_get_sys_load' in a[0]:
                        lpvLoadPower = float(a[-1])
                    elif 'ecoflow_pow_get_pv_sum' in a[0]:
                        lpvPower = float(a[-1])
                    elif 'ecoflow_pow_get_bp_cms' in a[0]:
                        lpvBatteryFlow = float(a[-1])
                    elif 'ecoflow_bp_soc' in a[0] and lpvSOC < 0:
                        lpvSOC = float(a[-1])
                    elif 'ecoflow_pcs_bp_soc' in a[0]:
                        lpvSOC = float(a[-1])
                    elif 'ecoflow_grid_voltage' in a[0]:
                        lpvVoltage = float(a[-1])

                values = (lpvPower, lpvLoadPower, temp, lpvVoltage, lpvBatteryFlow, lpvLoadPower, lpvSOC)
                db.insert_data(values)
            else:
                logger.info('No data received, retrying')
            time.sleep(10)

        except KeyboardInterrupt:
            signalHandler()
        except Exception as e:
            logger.info('Main: Sleeping 5 minutes: ' + str(e))
            time.sleep(5 * 60)

if __name__ == '__main__':
    main()
