// ZIP (stored): PNGs are already compressed. Used when the local server predates the export route.
const encoder=new TextEncoder();
const crcTable=Uint32Array.from({length:256},(_,i)=>{
 for(let bit=0;bit<8;bit++)i=(i>>>1)^((i&1)?0xedb88320:0);
 return i;
});
const slug=(name,fallback)=>name.normalize('NFKD').replace(/\p{M}/gu,'').replace(/[^a-zA-Z0-9_-]+/g,'-').replace(/^[-_]+|[-_]+$/g,'').slice(0,100)||fallback;
const header=size=>{
 const bytes=new Uint8Array(size),view=new DataView(bytes.buffer);
 return {bytes,u16:(offset,value)=>view.setUint16(offset,value,true),u32:(offset,value)=>view.setUint32(offset,value,true)};
};

export async function buildBatchZip(items){
 const files=items.filter(i=>i.status==='done'&&!i.deleted&&typeof i.image==='string'&&/^\/outputs\/[a-f0-9]{32}\.png$/.test(i.image)).sort((a,b)=>a.index-b.index);
 if(!files.length)throw Error('No hay imágenes disponibles para descargar en este lote.');
 const parts=[],directory=[];
 let offset=0,directorySize=0;
 for(const item of files){
  const response=await fetch(item.image);
  if(!response.ok)throw Error(`No se pudo descargar «${item.name}» (HTTP ${response.status}).`);
  const data=new Uint8Array(await response.arrayBuffer());
  const name=encoder.encode(`${String(item.index).padStart(4,'0')}_${slug(item.name,'imagen')}.png`);
  directorySize+=46+name.length;
  if(offset+30+name.length+data.length+directorySize+22>=0xffffffff)throw Error('Este lote es demasiado grande para descargarlo desde el navegador.');
  let crc=0xffffffff;
  for(const byte of data)crc=(crc>>>8)^crcTable[(crc^byte)&255];
  crc=(crc^0xffffffff)>>>0;
  const local=header(30);
  local.u32(0,0x04034b50);local.u16(4,20);local.u16(12,33);
  local.u32(14,crc);local.u32(18,data.length);local.u32(22,data.length);local.u16(26,name.length);
  const central=header(46);
  central.u32(0,0x02014b50);central.u16(4,20);central.u16(6,20);central.u16(14,33);
  central.u32(16,crc);central.u32(20,data.length);central.u32(24,data.length);central.u16(28,name.length);central.u32(42,offset);
  parts.push(local.bytes,name,data);
  directory.push(central.bytes,name);
  offset+=30+name.length+data.length;
 }
 const end=header(22);
 end.u32(0,0x06054b50);end.u16(8,files.length);end.u16(10,files.length);end.u32(12,directorySize);end.u32(16,offset);
 return new Blob([...parts,...directory,end.bytes],{type:'application/zip'});
}

export async function downloadBatchZip(batch){
 const zip=await buildBatchZip(batch.items);
 const url=URL.createObjectURL(zip),link=document.createElement('a');
 link.href=url;link.download=slug(batch.name.replace(/\.json$/i,''),'lote')+'.zip';
 link.click();
 setTimeout(()=>URL.revokeObjectURL(url),30000);
}
