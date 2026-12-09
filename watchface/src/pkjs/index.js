'use strict';
var Clay=require('@rebble/clay');
var name=require('../../package.json').pebble.displayName;
var hasWeather=name==='After Hours';
var weather=null;
var defaults={TimeFormat:0,DateFormat:0,Palette:0,SceneMode:0,WeatherEnabled:1};
function normalize(raw){
 var result={};
 Object.keys(defaults).forEach(function(key){
  var max={TimeFormat:2,DateFormat:3,Palette:3,SceneMode:4,WeatherEnabled:1}[key];
  var value=Number(raw[key]);
  result[key]=Number.isInteger(value)&&value>=0&&value<=max?value:defaults[key];
 });
 return result;
}
var config=[{type:'heading',defaultValue:name},
 {type:'select',messageKey:'TimeFormat',label:'Time format',defaultValue:'0',options:[{label:'Watch default',value:'0'},{label:'12 hour',value:'1'},{label:'24 hour',value:'2'}]},
 {type:'select',messageKey:'DateFormat',label:'Date',defaultValue:'0',options:[{label:'Off',value:'0'},{label:'YYYY-MM-DD',value:'1'},{label:'MM/DD/YYYY',value:'2'},{label:'DD/MM/YYYY',value:'3'}]},
 {type:'select',messageKey:'Palette',label:'Clock color',defaultValue:'0',options:[{label:'Original',value:'0'},{label:'Mint',value:'1'},{label:'Ice',value:'2'},{label:'Orchid',value:'3'}]}];
if(hasWeather) config=config.concat([
 {type:'select',messageKey:'SceneMode',label:'Window',defaultValue:'0',options:[{label:'Automatic',value:'0'},{label:'Day preview',value:'1'},{label:'Dusk preview',value:'2'},{label:'Night preview',value:'3'},{label:'Rain preview',value:'4'}]},
 {type:'toggle',messageKey:'WeatherEnabled',label:'Local weather',defaultValue:true},
 {type:'text',defaultValue:'The window follows local watch time. Current weather uses approximate phone location and Open-Meteo; readings expire after 90 minutes.'}]);
config.push({type:'submit',defaultValue:'Save to watch'});
var clay=new Clay(config,null,{autoHandleEvents:false});
var active=defaults,busy=false,lastAttempt=0;
function refresh(){
 if(!hasWeather||!active.WeatherEnabled||busy||Date.now()-lastAttempt<60000||!navigator.geolocation)return;
 busy=true;lastAttempt=Date.now();
 navigator.geolocation.getCurrentPosition(function(position){
  var request=new XMLHttpRequest();
  request.open('GET',weather.weatherUrl(position.coords.latitude,position.coords.longitude),true);
  request.timeout=12000;
  request.onload=function(){
   busy=false;
   if(!active.WeatherEnabled||request.status!==200)return;
   try{var parsed=weather.weatherMessage(JSON.parse(request.responseText),Math.floor(Date.now()/1000));
    if(parsed)Pebble.sendAppMessage({WeatherAt:parsed.WeatherAt,CurrentKind:parsed.CurrentKind});
   }catch(error){console.log('Weather response could not be read');}
  };
  request.onerror=request.ontimeout=request.onabort=function(){busy=false;};
  request.send();
 },function(){busy=false;},{timeout:12000,maximumAge:1800000,enableHighAccuracy:false});
}
function sendSaved(){
 var raw={};
 try{raw=JSON.parse(localStorage.getItem('clay-settings'))||{};}catch(error){console.log('Saved settings could not be read');}
 active=normalize(raw);
 Pebble.sendAppMessage(active,refresh);
}
Pebble.addEventListener('ready',function(){sendSaved();if(hasWeather)setInterval(refresh,1800000);});
Pebble.addEventListener('appmessage',function(event){if(event.payload&&event.payload.WeatherRequest)refresh();});
Pebble.addEventListener('showConfiguration',function(){Pebble.openURL(clay.generateUrl());});
Pebble.addEventListener('webviewclosed',function(event){
 if(!event||!event.response||event.response==='CANCELLED')return;
 try{clay.getSettings(event.response,false);sendSaved();}catch(error){console.log('Settings could not be saved');}
});
module.exports={normalize:normalize,config:config};
