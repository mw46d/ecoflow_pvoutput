#!/usr/bin/env python3

import datetime
import http.client
import logging
from logging import handlers
from logging.handlers import RotatingFileHandler
import os
import re
import sqlite3
import sys
import time
import urllib.request, urllib.parse, urllib.error

logger = logging.getLogger(__name__)

def setup_logging(log_file):
    log = logging.getLogger('')
    log.setLevel(logging.INFO)
    format = logging.Formatter("%(asctime)s - %(message)s")

    ch = logging.StreamHandler(sys.stderr)
    ch.setFormatter(format)
    log.addHandler(ch)

    if log_file:
        fh = handlers.RotatingFileHandler(log_file, maxBytes = (1048576 * 5), backupCount = 1)
        fh.setFormatter(format)
        log.addHandler(fh)

class Db:
    sql_statements = [
        """
            PRAGMA foreign_keys=OFF;
        """,
        """
            CREATE TABLE IF NOT EXISTS pw (
                "LogDate" TEXT PRIMARY KEY,
                "Power" REAL,
                "Consumption" REAL,
                "Temperature" REAL,
                "Voltage" REAL,
                "BatteryFlow" REAL,
                "LoadPower" REAL,
                "SOC" REAL
            );
        """,
        """
            CREATE VIEW IF NOT EXISTS View_pw AS
            SELECT      X.RndLogDate AS LogDate,
                        X.Date AS Date,
                        X.Time AS Time,
                        ROUND(AVG(X.Power),2) AS Power,
                        ROUND(AVG(X.Consumption),2) AS Consumption,
                        ROUND(AVG(X.Temperature),2) AS Temperature,
                        ROUND(AVG(X.Voltage),2) AS Voltage,
                        ROUND(AVG(X.BatteryFlow),2) AS BatteryFlow,
                        ROUND(AVG(X.LoadPower),2) AS LoadPower,
                        ROUND(AVG(X.SOC),2) AS SOC
            FROM        (
                        SELECT  datetime(LogDate,'localtime') AS LogDate,
                                datetime('2000-01-01 00:00:00', '+'||CAST((CAST(strftime('%s',datetime(datetime(LogDate,'+150 seconds'),'localtime')) - strftime('%s','2000-01-01 00:00:00')  AS INTEGER)/60)/5*5 AS TEXT)||' minutes') AS RndLogDate,
                                strftime('%H:%M',datetime('2000-01-01 00:00:00', '+'||CAST((CAST(strftime('%s',datetime(datetime('now','+150 seconds'),'localtime')) - strftime('%s','2000-01-01 00:00:00')  AS INTEGER)/60)/5*5 AS TEXT)||' minutes')) AS CurrentTime,
                                strftime('%H:%M',datetime('2000-01-01 00:00:00', '+'||CAST((CAST(strftime('%s',datetime(datetime(LogDate,'+150 seconds'),'localtime')) - strftime('%s','2000-01-01 00:00:00')  AS INTEGER)/60)/5*5 AS TEXT)||' minutes'))  AS Date,
                                strftime('%Y%m%d',datetime('2000-01-01 00:00:00', '+'||CAST((CAST(strftime('%s',datetime(datetime(LogDate,'+150 seconds'),'localtime')) - strftime('%s','2000-01-01 00:00:00')  AS INTEGER)/60)/5*5 AS TEXT)||' minutes'))  AS Time,
                                Power,
                                Consumption,
                                Temperature,
                                Voltage,
                                BatteryFlow,
                                LoadPower,
                                SOC
                        FROM    pw
                        ) X
            WHERE       X.CurrentTime<>X.Time
            GROUP BY    X.RndLogDate,
                        X.Date,
                        X.Time;
        """,
    ]

    def __init__(self, sqlite_file):
        self.sqlite_file = sqlite_file

        # Make sure, the DB exists
        try:
            # create a database connection
            conn = sqlite3.connect(self.sqlite_file)
            # create a cursor
            cursor = conn.cursor()
            # execute statements
            for statement in self.sql_statements:
                cursor.execute(statement)
            # commit the changes
            conn.commit()
            conn.close()

            logger.info(f"Db({sqlite_file}) successful")
        except sqlite3.OperationalError as e:
            logger.error(f"Db({sqlite_file}): Failed to create tables:", e)
            sys.exit(1)

    def insert_data(self, values):
        try:
            conn = sqlite3.connect(self.sqlite_file)
            c = conn.cursor()
            c.execute("PRAGMA journal_mode=wal")
            sql = "INSERT INTO pw VALUES(CURRENT_TIMESTAMP,?,?,?,?,?,?,?)"
            c.execute(sql, (values))
            conn.commit()
            conn.close()
        except Exception as e:
            logger.info("Db::insert_data: " + str(e))
            return False

    def get_data(self, sqldate):
        try:
            conn = sqlite3.connect(self.sqlite_file)
            c = conn.cursor()
            c.execute("PRAGMA journal_mode=wal")
            sql = "SELECT Date, Time, Power,Consumption,Temperature,Voltage,BatteryFlow,LoadPower,SOC FROM View_pw WHERE LogDate>'%s'" % sqldate
            c.execute(sql)
            rows = c.fetchall()
            conn.commit()
            conn.close()
        except Exception as e:
            logger.info("Db::get_data: " + str(e))
            return False

        return rows

    def delete_data(self, days):
        try:
            conn = sqlite3.connect(self.sqlite_file)
            c = conn.cursor()
            c.execute("PRAGMA journal_mode=wal")
            sql = "DELETE FROM pw WHERE LogDate < DATE('now', '-%d days')" % (days)
            c.execute(sql)
            conn.commit()
            conn.close()
        except Exception as e:
            logger.info("Db::delete_data: " + str(e))
            return False

def avg(l):
    return sum(l, 0.00) / len(l)

def getEFData(ip, port, inv_regex):
    response = []
    try:
        with urllib.request.urlopen('http://%s:%d/' % (ip, port)) as r:
            lines = r.read().decode('utf-8').split('\n')
            for l in lines:
                if re.match(f"^ecoflow_((bp_soc)|(grid_voltage)|(pcs_bp_soc)|(pow_get_(bp|pv|sys)_)).*{inv_regex}", l):
                    response.append(l)
    except Exception as e:
        logger.info("getEFData: " + str(e))

    return response

def getWFData(ip, port):
    response = []

    if ip == None:
        return response

    try:
        with urllib.request.urlopen('http://%s:%d/' % (ip, port)) as r:
            lines = r.read().decode('utf-8').split('\n')
            for l in lines:
                if re.match('^wf_device_outTemp_c', l):
                    response.append(l)
    except Exception as e:
        logger.info("getWFData: " + str(e))

    return response

class Connection():
    def __init__(self, api_key, system_id, host):
        self.host = host
        self.api_key = api_key
        self.system_id = system_id

    def get_status(self, date = None, time = None):
        path = '/service/r2/getstatus.jsp'
        params = {}
        if date:
            params['d'] = date
        if time:
            params['t'] = time
        params = urllib.parse.urlencode(params)

        response = self.make_request("GET", path, params)

        if response.status == 400:
            # Initialise a "No status found"
            return "%s,00:00,,,,,,," % datetime.datetime.now().strftime('%Y%m%d')
        if response.status != 200:
            raise Exception(response.read())

        return response.read().decode('utf-8')

    def add_status(self, date, time, energy_exp = None, power_exp = None, energy_imp = None, power_imp = None, temp = None, vdc = None, battery_flow = None, load_power = None, soc = None, site_power = None, load_voltage = None, ext_power_exp = None, cumulative = False):

        path = '/service/r2/addstatus.jsp'
        params = {
                'd': date,
                't': time
                }
        if energy_exp != None:
            params['v1'] = energy_exp
        if power_exp != None:
            params['v2'] = power_exp
        if energy_imp != None:
            params['v3'] = energy_imp
        if power_imp != None:
            params['v4'] = power_imp
        if temp != None:
            params['v5'] = temp
        if vdc != None:
            params['v6'] = vdc

        if battery_flow != None:
            params['b1'] = battery_flow
            params['b6'] = 3
            if soc != None:
                params['b2'] = soc

        if site_power != None:
            params['v7'] = site_power
        if load_power != None:
            params['v8'] = load_power
        if load_voltage != None:
            params['v11'] = load_voltage
        if ext_power_exp != None:
            params['v12'] = ext_power_exp
        if cumulative:
            params['c1'] = 1
        params = urllib.parse.urlencode(params)

        response = self.make_request('POST', path, params)

        if response.status == 400:
            raise ValueError(response.read())
        if response.status != 200:
            raise Exception(response.read())

    def make_request(self, method, path, params = None):
        conn = http.client.HTTPConnection(self.host)
        headers = {
                'Content-type': 'application/x-www-form-urlencoded',
                'Accept': 'text/plain',
                'X-Pvoutput-Apikey': self.api_key,
                'X-Pvoutput-SystemId': self.system_id
                }
        conn.request(method, path, params, headers)

        return conn.getresponse()
