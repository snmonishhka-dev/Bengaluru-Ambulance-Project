const statusText=document.getElementById('location-status');
const select=document.getElementById('hospitals');
const submit=document.getElementById('submit');
const type=document.getElementById('ambulance-type');
const radius=document.getElementById('radius');
let position=null, sequence=0;
function updateMode(){
  const emergency=type.value==='Emergency';
  radius.disabled=emergency;
  select.disabled=emergency;
  select.required=!emergency;
  submit.disabled=true;
}
async function find(lat,lng,label){
  position={lat,lng,label};
  const seq=++sequence, emergency=type.value==='Emergency';
  updateMode();
  document.getElementById('lat').value=lat;
  document.getElementById('lng').value=lng;
  statusText.textContent=label+' ('+lat.toFixed(4)+', '+lng.toFixed(4)+')';
  select.replaceChildren(new Option('Searching…',''));
  try {
    const params=new URLSearchParams({lat,lng,radius:radius.value,ambulance_type:type.value});
    const response=await fetch('/find_nearest_hospitals?'+params,{cache:'no-store'});
    if(!response.ok) throw Error();
    const hospitals=await response.json();
    if(seq!==sequence)return;
    select.replaceChildren();
    if(emergency && hospitals.length){
      const h=hospitals[0];
      select.add(new Option(h.name+' — '+h.distance+' km',h.name,true,true));
      select.value=h.name;
      submit.disabled=false;
    }else{
      select.add(new Option(hospitals.length?'Choose a hospital':'No hospitals found',''));
      hospitals.forEach(h=>select.add(new Option(h.name+' — '+h.distance+' km',h.name)));
      submit.disabled=!hospitals.length;
    }
  } catch(e){if(seq===sequence){select.replaceChildren(new Option('Search failed; try again',''));}}
}
document.getElementById('locate').onclick=()=>{
  if(!navigator.geolocation){statusText.textContent='GPS unavailable.';return;}
  navigator.geolocation.getCurrentPosition(p=>find(p.coords.latitude,p.coords.longitude,'Live pickup location'),()=>{statusText.textContent='Location unavailable.';},{enableHighAccuracy:true,timeout:15000});
};
document.getElementById('sample').onclick=()=>find(12.9716,77.5946,'Bengaluru demo pickup');
radius.onchange=()=>{if(position)find(position.lat,position.lng,position.label);};
type.onchange=()=>{updateMode();if(position)find(position.lat,position.lng,position.label);};
updateMode();
