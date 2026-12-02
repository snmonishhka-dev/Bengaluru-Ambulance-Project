let map=null, ambulance=null, initialized=false, watch=null;
const el=id=>document.getElementById(id);
if(window.L){map=L.map('map').setView([12.9716,77.5946],12);L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png',{attribution:'&copy; OpenStreetMap contributors',maxZoom:19}).addTo(map);}else{el('map').textContent='Map unavailable. Coordinates will still update.';}
async function refresh(){try{
 const response=await fetch('/'+trackingRole+'/get_latest_location/'+requestId);if(!response.ok)throw Error();const r=await response.json();
 el('status').textContent='Status: '+r.status+(r.mode==='demo'?' | SIMULATED TRACKING':r.mode==='gps'?' | Device GPS':'');
 el('details').textContent='Driver: '+(r.driver||'Not assigned')+' | Vehicle: '+(r.vehicle||'Not assigned')+' | Hospital: '+r.destination;
 const hasLocation=r.latitude!==null&&r.longitude!==null;
 el('coordinates').textContent=hasLocation?'Ambulance coordinates: '+r.latitude.toFixed(5)+', '+r.longitude.toFixed(5)+(r.mode==='gps'?' | Last GPS update: '+new Date(r.updated*1000).toLocaleTimeString():''):'Waiting for ambulance location.';
 if(el('share')){const active=r.status==='Dispatched'&&r.mode==='gps';el('share').hidden=!active||watch!==null;el('stop').hidden=watch===null;if(!active&&watch!==null)stopGPS();}
 if(map&&!initialized){L.marker([r.pickup_lat,r.pickup_lng]).addTo(map).bindPopup('Patient pickup');L.marker([r.hospital_lat,r.hospital_lng]).addTo(map).bindPopup('Hospital');map.fitBounds([[r.pickup_lat,r.pickup_lng],[r.hospital_lat,r.hospital_lng]],{padding:[30,30],maxZoom:14});initialized=true;}
 if(map&&hasLocation){const point=[r.latitude,r.longitude];if(!ambulance){ambulance=L.circleMarker(point,{radius:9,color:'#7b411d',fillOpacity:1}).addTo(map).bindPopup('Ambulance');}else ambulance.setLatLng(point);}
 }catch(e){el('status').textContent='Unable to refresh tracking; retrying.';}}
function stopGPS(){if(watch!==null)navigator.geolocation.clearWatch(watch);watch=null;el('gps-message').textContent='GPS sharing stopped.';refresh();}
if(el('share')){el('share').onclick=()=>{if(!navigator.geolocation){el('gps-message').textContent='GPS unavailable.';return;}watch=navigator.geolocation.watchPosition(async p=>{try{const result=await fetch('/update_location/'+requestId,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({lat:p.coords.latitude,lng:p.coords.longitude})});if(!result.ok)throw Error();el('gps-message').textContent='GPS location sent.';refresh();}catch(e){el('gps-message').textContent='Could not send GPS location.';}},e=>{stopGPS();el('gps-message').textContent=e.message;},{enableHighAccuracy:true});refresh();};el('stop').onclick=stopGPS;}
refresh();setInterval(refresh,3000);
