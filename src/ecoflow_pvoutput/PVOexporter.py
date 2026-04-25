#!/usr/bin/env python3

import datetime
import signal
import sys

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
    logger.info('Start PVOutput export')

    for sig in set(signal.Signals) - { signal.SIGKILL, signal.SIGSTOP }:
        signal.signal(sig, signalHandler)

    db = hlp.Db(cfg.sqlite_file)

    try:
        pvoutz = hlp.Connection(cfg.pvo_key, cfg.pvo_systemid, cfg.pvo_host)
        PVOStatus = pvoutz.get_status()
        pvodate = PVOStatus.split(",")[0]
        pvotime = PVOStatus.split(",")[1]
        sqldate = str(datetime.datetime.strptime(pvodate + " " + pvotime, "%Y%m%d %H:%M"))
        logger.debug("PVOdate: " + sqldate)

        rows = db.get_data(sqldate)
        if len(rows) > 0:
            for row in rows:
                pvPower = row[2]
                pvVoltage = row[5]
                pvBatteryFlow = row[6]
                pvLoadPower = row[7]
                pvSOC = row[8]
                if pvPower < 0:
                    pvPower = 0
                if pvLoadPower < 0:
                    pvLoadPower = 0
                pvTemp = row[4]
                pvConsumption = row[3] + pvBatteryFlow
                if pvConsumption < 0:
                    pvConsumption = 0
                pvHomeConsumption = row[3]
                if pvHomeConsumption < 0:
                    pvHomeConsumption = 0
                pvDate = row[1]
                pvTime = row[0]
                if cfg.extData == True:
                    pvoutz.add_status(pvDate, pvTime, power_exp = pvPower,
                                      power_imp = pvConsumption, site_power = pvHomeConsumption,
                                      temp = pvTemp,
                                      vdc = pvVoltage, battery_flow = pvBatteryFlow,
                                      load_power = pvLoadPower, soc = pvSOC)
                    std_out = "Date: " + str(pvDate) + " Time: " + str(pvTime) + " Watts: " + str(pvPower) + " Consuption: " + str(pvConsumption) + " Solar Voltage: " + str(pvVoltage) + " Battery Flow: "+ str(pvBatteryFlow) + " SOC: " + str(pvSOC) + " Temp: " + str(pvTemp) + " Load Power: " + str(pvLoadPower) + " Home Consumption: " + str(pvHomeConsumption)
                else:
                    pvoutz.add_status(pvDate, pvTime, power_exp = pvPower,
                                      power_imp = pvConsumption,
                                      temp = pvTemp,
                                      vdc = pvVoltage, battery_flow = pvBatteryFlow,
                                      soc = pvSOC)
                    std_out = "Date: " + str(pvDate) + " Time: " + str(pvTime) + " Watts: " + str(pvPower) + " Consuption: " + str(pvConsumption) + " Solar Voltage: " + str(pvVoltage) + " Battery Flow: "+ str(pvBatteryFlow) + " SOC: " + str(pvSOC) + " Temp: " + str(pvTemp)

                logger.debug("Pushed: " + std_out)
        else:
            logger.info("No data returned")               
    except KeyboardInterrupt:
        signalHandler()
    except Exception as e:
        logger.info("[ERROR] %s" % str(e))

    # clean up db
    db.delete_data(cfg.retain_days)

    logger.info('End PVOutput export')

if __name__ == '__main__':
    main()

