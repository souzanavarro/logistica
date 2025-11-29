import React, { useEffect, useRef, useState } from 'react'
import mapboxgl from 'mapbox-gl'

const API_BASE = import.meta.env.VITE_API_BASE || 'https://localhost/api'
const WS_BASE = import.meta.env.VITE_WS_BASE || 'wss://localhost/ws'
const ML_BASE = import.meta.env.VITE_ML_BASE || 'https://localhost/ml'
const TOKEN = import.meta.env.VITE_MAPBOX_TOKEN
mapboxgl.accessToken = TOKEN

export default function App(){
  const mapRef = useRef(null)
  const markerRef = useRef(null)
  const [vehicleId, setVehicleId] = useState(1)
  const [distanceKm, setDistanceKm] = useState(100)
  const [liters, setLiters] = useState(50)
  const [costPred, setCostPred] = useState(null)
  const [risk, setRisk] = useState(null)

  useEffect(() => {
    const map = new mapboxgl.Map({ container: mapRef.current, style: 'mapbox://styles/mapbox/streets-v12', center: [-47.1, -23.2], zoom: 10 })
    map.addControl(new mapboxgl.NavigationControl())
    markerRef.current = new mapboxgl.Marker({color:'#1DA1F2'})
    map.on('load', async () => {
      const r = await fetch(`${API_BASE}/positions/${vehicleId}`)
      const data = await r.json()
      if(data && data.length){ const p = data[0]; markerRef.current.setLngLat([p.lon, p.lat]).addTo(map); map.flyTo({center:[p.lon,p.lat], zoom:12}) }
    })
    return () => map.remove()
  }, [])

  useEffect(() => {
    const ws = new WebSocket(`${WS_BASE}/vehicles/${vehicleId}`)
    ws.onmessage = async () => {
      const r = await fetch(`${API_BASE}/positions/${vehicleId}`)
      const [p] = await r.json()
      if(p){ markerRef.current.setLngLat([p.lon,p.lat]) }
    }
    return () => ws.close()
  }, [vehicleId])

  const predict = async () => {
    try{
      const payload = { distance_km: Number(distanceKm), liters: Number(liters) }
      const c = await fetch(`${ML_BASE}/predict/consumption`, { method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify(payload) }).then(r=>r.json())
      const b = await fetch(`${ML_BASE}/predict/behavior`, { method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify(payload) }).then(r=>r.json())
      setCostPred(c.cost_total_pred ?? null)
      setRisk(b.risky ?? null)
    }catch(e){ setCostPred(null); setRisk(null) }
  }

  useEffect(()=>{ predict() }, [])

  return (
    <>
      <div className='panel'>
        <label>Vehicle ID&nbsp;</label>
        <input type='number' value={vehicleId} onChange={e=>setVehicleId(+e.target.value)} />
      </div>
      <div className='cards'>
        <div className='card'>
          <h4>Previsão de Custo</h4>
          <div style={{display:'flex',gap:8}}>
            <input type='number' value={distanceKm} onChange={e=>setDistanceKm(e.target.value)} placeholder='km' />
            <input type='number' value={liters} onChange={e=>setLiters(e.target.value)} placeholder='litros' />
            <button onClick={predict}>Calcular</button>
          </div>
          <p>{costPred!==null? `R$ ${Number(costPred).toFixed(2)}` : '—'}</p>
        </div>
        <div className='card'>
          <h4>Risco de Comportamento</h4>
          <p>{risk===null? '—' : (risk? 'Alto' : 'Baixo')}</p>
        </div>
      </div>
      <div id='map' ref={mapRef}></div>
    </>
  )
}
