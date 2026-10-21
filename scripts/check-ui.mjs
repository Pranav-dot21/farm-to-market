import fs from 'node:fs';
import vm from 'node:vm';
import assert from 'node:assert/strict';
import {transformSync} from 'esbuild';
import { createRequire } from 'node:module';
const require=createRequire(import.meta.url);
function load(file){
 const source=transformSync(fs.readFileSync(file,'utf8'),{format:'cjs',loader:'ts',target:'es2022'}).code;
 const module={exports:{}};const context={module,exports:module.exports,require:name=>name==='./api'?{}:require(name),Date,URLSearchParams,Math};vm.runInNewContext(source,context);return module.exports;
}
const {languages,translations}=load('src/context/translations.ts');
for(const lang of languages){
 assert.deepEqual(Object.keys(translations[lang]).sort(),Object.keys(translations.en).sort());
 for(const [key,value] of Object.entries(translations[lang]))assert.ok(typeof value==='string'&&value.length,`${lang}: ${key}`);
}
for(const file of fs.readdirSync('src/components/features').filter(f=>f.endsWith('.tsx'))){
 const source=fs.readFileSync('src/components/features/'+file,'utf8');
 for(const match of source.matchAll(/\bt\('([^']+)'\)/g))assert.ok(translations.en[match[1]],`${file}: missing ${match[1]}`);
}
const {summarize,distance,directionsURL}=load('src/lib/market.ts');
const data=[{date:'2026-10-02',price:20,is_predicted:false,market:'M'},{date:'2026-10-01',price:10,is_predicted:false,market:'M'},{date:'2026-10-03',price:25,is_predicted:true,market:'M'},{date:'2026-11-01',price:99,is_predicted:true,market:'M'}];
const summary=summarize(data,'M');assert.equal(summary.current,20);assert.equal(summary.change,100);assert.equal(summary.peak,25);assert.equal(summary.peakDate,'2026-10-03');
assert.equal(distance({lat:0,lng:0},{lat:0,lng:1}),111);
assert.equal(distance(undefined,{lat:0,lng:1}),null);
const url=new URL(directionsURL({lat:28,lng:77},'28.61,77.2'));assert.equal(url.searchParams.get('origin'),'28.61,77.2');assert.equal(url.searchParams.get('destination'),'28,77');
console.log(`UI checks passed: ${languages.length} languages, ${Object.keys(translations.en).length} translated keys, price forecasts, distances and directions.`);
