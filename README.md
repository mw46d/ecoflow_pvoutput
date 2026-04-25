# Ecoflow Prometheus -> PVOutput 

## Overview

I had already modified the [ecoflow_exporter](https://github.com/mw46d/ecoflow_exporter) to handle the MQTT messages for my
Ecoflow Ocean Pro setup and make the data points available for Prometheus. This project acts as another 'scraper' of the
available data and averages them over five minutes before sending them on to PVOutput. So, the two would also work together
without the Prometheus & Grafana containers.

This project is based on the ideas of [Powerwall2PVOutput](https://github.com/ekul135/Powerwall2PVOutput). I liked the setup.


## Installation

Easiest usage of this is to use the container image!
The `TZ` is very important because the PVOutput expects it's data in the local timezone!
There are optional WF settings, they are for a similar exporter of Weatherflow Tempest data.

```
docker run -d \
    -e TZ=America/Los_Angeles \
    -e PVOUT_KEY="<your_API_key" \
    -e PVOUT_SID="<your_SID" \
    -e PVOUT_EF_EXPORTER_IP="<IP_of_ecoflow_exporter>" \
    -e PVOUT_EF_EXPORTER_PORT=<port_of_ecoflow_exporter>" \
    -e PVOUT_EF_EXPORTER_DEVICE="<device_SN/name>" \
    -e PVOUT_WF_EXPORTER_IP="<IP_of_weatherflow_exporter" \
    -e PVOUT_WF_EXPORTER_PORT=<port_of_weatherflow_exporter \
    ghcr.io/mw46d/ecoflow_pvoutput
```

The logs can be viewed with

```
docker logs <docker_id>
```

There is also a setup.py, which is also used for the container. That could be used for a local installation.


## Configuration

The Configuration is done through either the config.py or via environment variables. For the
conatiner, the evnvironment variables are probably easier.


## Changelog

### 0.1

Initial release
