#!/usr/bin/env bash
set -e
DATA_DIR=osrm-data
mkdir -p ${DATA_DIR}

docker run -t --rm -v $(pwd)/${DATA_DIR}:/data osrm/osrm-backend bash -lc "  apt-get update && apt-get install -y wget &&   cd /data &&   wget -N http://download.geofabrik.de/south-america/brazil/sao-paulo-latest.osm.pbf &&   osrm-extract -p /opt/osrm/profiles/car.lua /data/sao-paulo-latest.osm.pbf &&   osrm-partition /data/sao-paulo-latest.osrm &&   osrm-customize /data/sao-paulo-latest.osrm &&   ln -sf /data/sao-paulo-latest.osrm /data/region.osrm "

echo "OK. Inicie o serviço OSRM do compose e use OSRM_URL=http://osrm:5000"
