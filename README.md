# Fleet Platform — PRO Integrado (Cobli/Omnitracs style)

Inclui: Alertas em tempo real (WS), BI com Mapbox + OSRM Match, WebApp React + cards de predição (MLflow), S3/MinIO, OSRM (ETA/match), MLflow UI, Celery, Keycloak (dev), Prometheus+Grafana com **dois dashboards** (API e KPIs logísticos), Mobile (Expo) offline-first e scripts **OSRM São Paulo**.

## Subir
1. TLS dev:
   ```bash
   bash scripts/gen-selfsigned.sh
   ```
2. (Opcional) OSRM SP:
   ```bash
   bash scripts/osrm_sp.sh
   ```
3. Compose:
   ```bash
   MAPBOX_TOKEN=SEU_TOKEN docker compose up -d --build
   ```

### Acessos
- WebApp (React): `https://localhost`
- API: `https://localhost/api`
- BI (Streamlit): `https://localhost/bi/`
- MLflow: `http://localhost:5000`
- Model Serving: `https://localhost/ml/`
- MinIO: `http://localhost:9001`
- Grafana: `http://localhost:3001` (admin/admin)
- Prometheus: `http://localhost:9090`

## Dashboards Grafana
- **Fleet API — Métricas**: requests totais, por endpoint e **p95** com `histogram_quantile()` + `rate()` (prática oficial). 
- **Fleet — KPIs Logísticos**: **km/l** e **R$/km** por veículo (com base nos counters `distance_km_total`, `fuel_liters_total`, `fuel_cost_total`) e **alertas/hora**.

## OSRM
- `match/v1` para **map-matching** (traço ajustado em ruas) e `route/v1` para **ETA** — conforme a documentação oficial do OSRM (serviços e parâmetros). 
- Script `scripts/osrm_sp.sh` baixa **São Paulo** (`sao-paulo-latest.osm.pbf`) e prepara `region.osrm` com **MLD** (`osrm-extract`, `osrm-partition`, `osrm-customize`).

## Model Serving (MLflow)
- Carrega o **último run** do experimento `fleet-consumption` e publica `/predict/consumption` e `/predict/behavior`. **PyFunc** é usado para inferência genericamente.

## Mobile (Expo)
- Checklist + fotos (upload via `/api/upload`) e fila **offline-first**.

## SLOs sugeridos
- Disponibilidade ≥ 99.5%/mês; Latência p95 < 200ms (GET) / 500ms (POST); ingestão fim-a-fim < 2s.

## Segurança
- Keycloak (dev) pronto; em produção use OIDC/JWKS com validação de assinatura e TLS real (Let's Encrypt).
