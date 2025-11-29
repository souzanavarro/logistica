import React, { useEffect, useState } from 'react';
import { Button, Text, TextInput, View, Image, ScrollView } from 'react-native';
import * as ImagePicker from 'expo-image-picker';
import AsyncStorage from '@react-native-async-storage/async-storage';

const API_BASE = process.env.API_BASE || 'https://localhost/api';

export default function App(){
  const [vehicleId, setVehicleId] = useState('1');
  const [answers, setAnswers] = useState({});
  const [photo, setPhoto] = useState(null);
  const [queue, setQueue] = useState([]);

  useEffect(() => { (async ()=>{
      const q = await AsyncStorage.getItem('queue');
      setQueue(q? JSON.parse(q): []);
  })(); },[]);

  const pickImage = async () => {
    const res = await ImagePicker.launchImageLibraryAsync({quality:0.7});
    if(!res.canceled){ setPhoto(res.assets[0]); }
  };

  const uploadImage = async (uri) => {
    const form = new FormData();
    const filename = uri.split('/').pop();
    form.append('file', { uri, name: filename, type: 'image/jpeg' });
    const r = await fetch(`${API_BASE}/upload`, { method:'POST', body: form });
    return await r.json();
  };

  const submitChecklist = async () => {
    const item = { vehicle_id: Number(vehicleId), answers, ts: Date.now(), attachments: [] };
    try {
      if(photo){ const up = await uploadImage(photo.uri); item.attachments.push(up.key); }
      const r = await fetch(`${API_BASE}/checklist/submit`, { method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify(item) });
      if(r.ok){ alert('Enviado'); return; }
      throw new Error('offline');
    } catch(e){
      const nq = [...queue, item];
      await AsyncStorage.setItem('queue', JSON.stringify(nq));
      setQueue(nq); alert('Salvo offline');
    }
  };

  const flushQueue = async () => {
    const q = [...queue];
    const left = [];
    for(const item of q){
      try { const r = await fetch(`${API_BASE}/checklist/submit`, { method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify(item) }); if(!r.ok) left.push(item); }
      catch(e){ left.push(item); }
    }
    await AsyncStorage.setItem('queue', JSON.stringify(left));
    setQueue(left); alert('Fila processada');
  };

  return (
    <ScrollView style={{padding:16}}>
      <Text>Checklist Veículo</Text>
      <TextInput value={vehicleId} onChangeText={setVehicleId} placeholder='Vehicle ID' keyboardType='numeric' style={{borderWidth:1,marginVertical:8}} />
      <Text>Pneus ok?</Text>
      <TextInput onChangeText={(t)=>setAnswers({...answers, pneus:t})} style={{borderWidth:1,marginVertical:8}} />
      <Text>Freios ok?</Text>
      <TextInput onChangeText={(t)=>setAnswers({...answers, freios:t})} style={{borderWidth:1,marginVertical:8}} />
      {photo && <Image source={{uri: photo.uri}} style={{height:200}} />} 
      <Button title='Selecionar Foto' onPress={pickImage} />
      <View style={{height:12}} />
      <Button title='Enviar Checklist' onPress={submitChecklist} />
      <View style={{height:12}} />
      <Button title='Sincronizar Offline' onPress={flushQueue} />
      <Text>Itens na fila: {queue.length}</Text>
    </ScrollView>
  );
}
