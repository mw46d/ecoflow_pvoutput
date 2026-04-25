#!/usr/bin/env python3

import os

# PVoutput information
pvo_host = "pvoutput.org"
pvo_key = os.getenv("PVOUT_KEY", "<your key>")
pvo_systemid = os.getenv("PVOUT_SID", "<your_sid>")

# Ecoflow -> Prometheus exporter information
# The collector 'scrapes' the same web interface
EF_collector_IP = os.getenv("PVOUT_EF_EXPORTER_IP", "localhost")
EF_collector_port = int(os.getenv("PVOUT_EF_EXPORTER_PORT", 9091))
# 'device' value from the EF exporter to select
EF_inverter_regex = os.getenv("PVOUT_EF_EXPORTER_DEVICE", ".*")

# Weatherflow -> Prometheus exporter information
# The collector 'scrapes' the same web interface
WF_collector_IP = os.getenv("PVOUT_WF_EXPORTER_IP")
WF_collector_port = int(os.getenv("PVOUT_WF_EXPORTER_PORT"))

# Script configuration
extData = True
log_file = None
sqlite_file = os.getenv("PVOUT_SQLITE_FILE", "ef.sqlite")
retain_days = int(os.getenv("PVOUT_SQLITE_RETAIN", 30)) # days to retain data in db
