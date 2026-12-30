#!/bin/sh
# Ejecutar donde ya existe la imagen fijada de Reactive Resume 6.1.4.
# El perfil ficticio nunca se guarda en la base de datos.
set -eu
img='ghcr.io/reactive-resume/reactive-resume@sha256:dba9a5670a1c4583beb70054fa8424d5a743b5a2b93d5664651825e3027216b3'
docker image inspect "$img" >/dev/null
docker run --rm --pull=never -i --network bridge --read-only --tmpfs /tmp:rw,nosuid,nodev,size=64m --cap-drop=ALL --security-opt no-new-privileges --memory=650m --cpus=1 --entrypoint node "$img" --input-type=module - <<'JS'
import {createHash} from "node:crypto";
import {defaultResumeData} from "./apps/server/dist/default-81911590.mjs";
import render from "./apps/server/dist/pdf-worker.mjs";
const standardFetch=globalThis.fetch;
const destinations=new Set();
globalThis.fetch=async (resource,opts)=>{
 const u=new URL(resource.url||resource);
 if(u.hostname!=="fonts.gstatic.com"||u.protocol!=="https:"||!['GET','HEAD'].includes(opts?.method||'GET'))throw Error('Solo acceso a fuentes por HTTPS');
 if(!destinations.has(u.hostname)) {destinations.add(u.hostname); console.log("Fuente remota",u.hostname)}
 return standardFetch(resource,{...opts,signal:AbortSignal.timeout(18000)})
}
const data=structuredClone(defaultResumeData);
data.basics.name="Perfil de prueba";
data.basics.headline="Laboratorio de sistemas";
data.picture.hidden=true;
data.summary.content="<p>Prueba de exportacion de un documento ficticio.</p>";
try {
const f=await render({data, filename:"Ensayo.pdf",uploadOrigin:"http://localhost:3000",locale:"es",language:"es"});
const b=Buffer.from(await f.arrayBuffer());
console.log("tipo",f.type,"bytes",b.length,"inicio",b.subarray(0,5).toString(),"fin",b.subarray(-64).includes("%%EOF"),"sha256",createHash("sha256").update(b).digest("hex"));
if(!b.subarray(0,5).equals(Buffer.from("%PDF-"))||!b.subarray(-64).includes("%%EOF"))process.exit(2);
} catch(e){console.log(String(e.message).slice(0,290),String(e.stack).split("\n").slice(1,4).join(" ").slice(0,340));process.exit(3)}
JS
