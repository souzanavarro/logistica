from fastapi import FastAPI
import os, mlflow
import pandas as pd
from mlflow.tracking import MlflowClient

TRACKING=os.getenv('MLFLOW_TRACKING_URI','http://mlflow:5000')
mlflow.set_tracking_uri(TRACKING)
client = MlflowClient(TRACKING)

exp = client.get_experiment_by_name('fleet-consumption')
consumption_model=None
behavior_model=None
if exp:
    runs = mlflow.search_runs(exp.experiment_id, order_by=['start_time DESC'])
    for _, r in runs.iterrows():
        rid = r['run_id']
        try:
            consumption_model = mlflow.pyfunc.load_model(f"runs:/{rid}/model")
            behavior_model = mlflow.pyfunc.load_model(f"runs:/{rid}/behavior_model")
            break
        except Exception:
            continue

app = FastAPI(title='Fleet Model Serving')

@app.get('/health')
def health():
    return {'status':'ok', 'consumption_model': bool(consumption_model is not None)}

@app.post('/predict/consumption')
def predict_consumption(payload: dict):
    if not consumption_model: return {'error':'no-model'}
    df=pd.DataFrame([payload]); y=consumption_model.predict(df)
    return {'cost_total_pred': float(y[0])}

@app.post('/predict/behavior')
def predict_behavior(payload: dict):
    if not behavior_model: return {'error':'no-model'}
    df=pd.DataFrame([payload]); y=behavior_model.predict(df)
    return {'risky': bool(int(y[0])==1)}
