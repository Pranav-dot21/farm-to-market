export class ApiError extends Error { constructor(message:string,public status:number,public code:string=''){super(message);} }
export async function api<T=any>(path:string, options:RequestInit={}):Promise<T> {
  const response=await fetch('/api'+path,{credentials:'same-origin',...options,headers:{'Content-Type':'application/json',...options.headers}});
  const data=await response.json().catch(()=>({error:'Invalid server response'}));
  if(!response.ok)throw new ApiError(data.error || 'Request failed',response.status,data.errorCode||'');
  return data;
}
export const put=(path:string,data:any)=>api(path,{method:'PUT',body:JSON.stringify(data)});
export const post=(path:string,data:any={})=>api(path,{method:'POST',body:JSON.stringify(data)});
export function downloadCSV(filename:string,rows:(string|number)[][]) {
  const escape=(value:string|number)=>'"'+String(value).replace(/^[=+@-]/,"'$&").replace(/"/g,'""')+'"';
  const blob=new Blob(['\uFEFF'+rows.map(row=>row.map(escape).join(',')).join('\r\n')],{type:'text/csv;charset=utf-8'});
  const url=URL.createObjectURL(blob);const a=document.createElement('a');a.href=url;a.download=filename;a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
}
