import fs from 'node:fs/promises';
import {Workbook,SpreadsheetFile} from '@oai/artifact-tool';
const wb=Workbook.create();
const s=wb.worksheets.add('Prices');
s.getRange('A1:G1').values=[['crop','market','state','district','variety','date','price']];
s.getRange('A1:G11').format.font={name:'Arial',size:11};
s.getRange('A1:G1').format.fill='#243746';
s.getRange('A1:G1').format.font={name:'Arial',size:11,bold:true,color:'#FFFFFF'};
s.getRange('A1:G11').format.columnWidth=20;
s.getRange('A1:G11').format.rowHeight=24;
s.getRange('A2:G11').format.fill='#FFF8DC';
s.getRange('F2:F11').setNumberFormat('yyyy-mm-dd');
s.getRange('G2:G11').setNumberFormat('0.00');
const n=wb.worksheets.add('Instructions');
n.getRange('A1:A8').values=[['How to enter mandi prices'],['Enter one actual price report per row on the Prices sheet.'],['Required: crop, market, date and price. Other columns are optional.'],['Use a report date such as 2026-10-05. Do not enter future dates.'],['Use the crop name shown in the app, for example Wheat or Tomato.'],['Enter the price as a number. Use the same unit for every row.'],['Choose the matching unit in the app: rupees per kg or per quintal.'],['Save, then choose this file in Prices and click Upload prices.']];
n.getRange('A1:A8').format.font={name:'Arial',size:11};
n.getRange('A1:A8').format.columnWidth=90;
n.getRange('A1:A8').format.rowHeight=30;
n.getRange('A1').format.font={name:'Arial',size:13,bold:true};
console.log((await wb.inspect({kind:'table',range:'Prices!A1:G2',include:'values',tableMaxRows:2,tableMaxCols:7})).ndjson);
console.log((await wb.inspect({kind:'match',searchTerm:'#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A|#NUM!',options:{useRegex:true,maxResults:10}})).ndjson);
for(const name of ['Prices','Instructions']){
 const png=await wb.render({sheetName:name,range:name==='Prices'?'A1:G6':'A1:A8',scale:1,format:'png'});
 await fs.writeFile(new URL(name+'.png',import.meta.url),new Uint8Array(await png.arrayBuffer()));
}
const out=await SpreadsheetFile.exportXlsx(wb);
await out.save(new URL('mandi-prices.xlsx',import.meta.url).pathname.replace(/^\/([A-Za-z]:)/,'$1'));
