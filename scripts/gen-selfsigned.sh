#!/usr/bin/env bash
set -e
mkdir -p nginx/certs
openssl req -x509 -newkey rsa:4096 -sha256 -days 365 -nodes   -keyout nginx/certs/server.key -out nginx/certs/server.crt   -subj "/C=BR/ST=SP/L=Cabreuva/O=Fleet/OU=Dev/CN=localhost"
