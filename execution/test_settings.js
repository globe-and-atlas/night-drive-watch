'use strict';
const assert=require('assert');
const fs=require('fs');
const vm=require('vm');
const path=require('path');
const root=path.resolve(__dirname,'..');
const handlers={};
let saved={},packet=null,ack=null;
function Clay(){this.generateUrl=()=> 'settings';this.getSettings=()=>{saved={TimeFormat:2,DateFormat:1,Palette:2,WeatherEnabled:0};};}
const context={module:{exports:{}},console,Date,Number,JSON,String,setInterval:()=>{},
 navigator:{geolocation:null},localStorage:{getItem:()=>JSON.stringify(saved)},
 require(name){if(name==='@rebble/clay')return Clay;
 if(name==='../../package.json')return JSON.parse(fs.readFileSync(path.join(root,'watchface/package.json')));
 if(name==='./weather')return require(path.join(root,'watchface/src/pkjs/weather.js'));
 throw new Error(name);},
 Pebble:{addEventListener:(name,fn)=>handlers[name]=fn,sendAppMessage:(value,done)=>{packet=value;ack=done;},openURL:()=>{}}};
vm.runInNewContext(fs.readFileSync(path.join(root,'watchface/src/pkjs/index.js'),'utf8'),context);
handlers.ready();assert.strictEqual(packet.TimeFormat,0);
handlers.webviewclosed({response:'CANCELLED'});assert.strictEqual(packet.TimeFormat,0);
handlers.webviewclosed({response:'settings-packet'});assert.strictEqual(packet.TimeFormat,2);assert.strictEqual(packet.Palette,2);
handlers.ready();assert.strictEqual(packet.TimeFormat,2);
const normalized=context.module.exports.normalize({Palette:99,TimeFormat:-1,DateFormat:3,WeatherEnabled:false});
assert.strictEqual(normalized.Palette,0);assert.strictEqual(normalized.TimeFormat,0);assert.strictEqual(normalized.DateFormat,3);assert.strictEqual(normalized.WeatherEnabled,0);
console.log('PASS settings save/cancel/reload and malformed choices');
