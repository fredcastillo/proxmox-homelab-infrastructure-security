#!/bin/bash
# Ensayo aislado en un invitado Linux ya preparado con las tres imágenes indicadas.
# No publica puertos ni utiliza volúmenes de la instalación existente.
set -eu
if [ "${1:-}" != "--ensayo-aislado" ];then
  echo 'Uso: bash ensayar-cv-api.sh --ensayo-aislado' >&2
  exit 2
fi
command -v openssl >/dev/null
command -v docker >/dev/null
test "$(awk '/MemAvailable:/{print $2}' /proc/meminfo)" -gt 900000
cvImage='ghcr.io/reactive-resume/reactive-resume@sha256:dba9a5670a1c4583beb70054fa8424d5a743b5a2b93d5664651825e3027216b3'
pgImage='postgres@sha256:84962f84a57fd2e6333de040999ad81cb6497e10bbf428579955fec06c5db325'
cacheImage='redis@sha256:7f7d30b7fdd09467bac58198a1f166dd69789d348d4fe859cccb20e0cf287fbe'
for im in "$cvImage" "$pgImage" "$cacheImage";do docker image inspect "$im" --format '{{.Id}}' >/dev/null;done
app='';db='';cache=''
finish_test(){
 for instance in "$app" "$cache" "$db"; do
   if [ -n "$instance" ] && [ "$(docker inspect --format '{{index .Config.Labels "lab.scope"}}' "$instance" 2>/dev/null)" = "$scope" ]; then
     docker stop --time 10 "$instance" >/dev/null || true
   fi
 done
 for i in $(seq 1 12); do [ -z "$(docker ps -aq --filter "label=lab.scope=$scope")" ] && break; sleep 1;done
 echo "Instancias del ensayo que quedan: $(docker ps -aq --filter "label=lab.scope=$scope" |wc -l)"
}
scope="cv-test-$(cat /proc/sys/kernel/random/uuid)"
trap finish_test EXIT
trap 'exit 130' INT TERM
export POSTGRES_PASSWORD="$(openssl rand -hex 24)"
export AUTH_SECRET="$(openssl rand -hex 40)"
export DATABASE_URL="postgresql://demo:$POSTGRES_PASSWORD@127.0.0.1:5432/demo"
db=$(docker run --pull=never --rm -d --label "lab.scope=$scope" --network bridge --memory=185m --cpus=0.65 --tmpfs /var/lib/postgresql/data:rw,nosuid,nodev,size=115m -e POSTGRES_USER=demo -e POSTGRES_DB=demo -e POSTGRES_PASSWORD "$pgImage" postgres -c listen_addresses=127.0.0.1 -c shared_buffers=16MB -c max_connections=12)
cache=$(docker run --pull=never --rm -d --label "lab.scope=$scope" --network "container:$db" --memory=48m --cpus=0.3 --tmpfs /data:rw,nosuid,nodev,size=8m "$cacheImage" redis-server --bind 127.0.0.1 --appendonly no --save '')
for n in $(seq 1 40); do docker exec "$db" pg_isready -h 127.0.0.1 -U demo -d demo >/dev/null 2>&1 && break; sleep 1; done
docker exec "$db" pg_isready -h 127.0.0.1 -U demo -d demo
docker exec "$cache" redis-cli ping
app=$(docker run --pull=never --rm -d --label "lab.scope=$scope" --network "container:$db" --memory=650m --cpus=1.2 --cap-drop=ALL --security-opt no-new-privileges --tmpfs /app/data:rw,nosuid,nodev,size=30m --tmpfs /tmp:rw,nosuid,nodev,size=80m -e AUTH_SECRET -e DATABASE_URL -e DATABASE_POOL_MAX=3 -e REDIS_URL=redis://127.0.0.1:6379 -e APP_URL=http://127.0.0.1:3000 -e PORT=3000 -e STORAGE_BACKEND=local -e LOCAL_STORAGE_PATH=/app/data -e NODE_OPTIONS=--max-old-space-size=352 --entrypoint node "$cvImage" apps/server/dist/index.mjs)
unset DATABASE_URL POSTGRES_PASSWORD AUTH_SECRET
for i in $(seq 1 45);do
 if ! docker inspect "$app" --format '{{.State.Running}}' 2>/dev/null | grep -qx true; then echo "Error en arranque del servicio de prueba";exit 3;fi
 if docker exec "$app" node -e "fetch('http://127.0.0.1:3000/api/health',{signal:AbortSignal.timeout(1500)}).then(r=>process.exit(r.ok?0:1)).catch(()=>process.exit(1))" >/dev/null 2>&1;then break;fi
 sleep 1
done
docker exec -i "$app" node --input-type=module - <<'JS'
import {randomBytes,createHash} from 'node:crypto';
const origin="http://127.0.0.1:3000"
for(let i=0;i<65;i++){
 try{const r=await fetch(origin+'/api/health',{signal:AbortSignal.timeout(2000)});if(r.ok){console.log("Salud de la instancia aislada",r.status);break}}catch{}
 if(i===64)throw Error("Fallo el arranque de la instancia de ensayo")
 await new Promise(resolve=>setTimeout(resolve,1000))
}
let cookie=''
async function call(path,method='GET',data=null){
 const res=await fetch(new URL(path,origin),{method,headers:{Origin:origin,'User-Agent':'QA-CV/1.0',...(data?{'Content-Type':'application/json'}:{}),...(cookie?{cookie}:{})},body:data?JSON.stringify(data):null,redirect:'manual',signal:AbortSignal.timeout(70000)})
 if (res.headers.getSetCookie().length)cookie=res.headers.getSetCookie().map(c=>c.split(';')[0]).join('; ')
 const typ=res.headers.get('content-type')||''
 if(typ.includes("application/pdf")){let b=Buffer.from(await res.arrayBuffer());if(!b.subarray(0,5).equals(Buffer.from('%PDF-'))||!b.subarray(-64).includes('%%EOF'))throw Error('No es PDF');console.log('PDF',res.status,b.length,'bytes',createHash("sha256").update(b).digest('hex'));return {pdf:true}}
 const o=typ.includes('json')?await res.json():{}
 console.log(method,res.status,typ.split(';')[0],typeof o==='string'?'cadena':Object.keys(o||{}).slice(0,12).join(' '))
 if(!res.ok){console.log('Diagnóstico',String(o?.code||o?.error?.code||'').slice(0,60),JSON.stringify(o?.data?.issues?.map(i=>i.path))?.slice(0,170));throw Error("Operación fallida "+res.status)}
 return o
}
const mail="synthetic@example.invalid"
const pw=randomBytes(24).toString('hex')+'!Ay'
await call('/api/auth/sign-up/email','POST',{email:mail,password:pw,name:'Perfil de prueba',username:'demoqa'})
if(!cookie)await call('/api/auth/sign-in/email','POST',{email:mail,password:pw})
const session=await call('/api/auth/get-session')
if(session.user?.email!==mail)throw Error('La sesión de prueba no coincide')
console.log("Cuenta de ensayo y sesión verificadas")
const prefix='/api/openapi/resumes'
const answer=await call(prefix,'POST',{name:"Perfil de laboratorio",tags:[],withSampleData:false})
const id=answer?.id||answer
if(typeof id!=='string'||!/^[A-Za-z0-9_-]+$/.test(id))throw Error('Falta ID de la prueba')
const url=prefix+'/'+id
const model=await call(url)
if(model.isPublic||!model.data)throw Error('Verificar modelo privado')
let data=model.data
data.basics.name="Perfil de prueba"
data.basics.headline="Laboratorio de sistemas"
data.picture.hidden=true
data.summary.content="<p>Prueba de exportacion de un documento ficticio.</p>"
await call(url,'PUT',{data})
const check=await call(url)
if(check.data.basics.headline!==data.basics.headline || check.isPublic)throw Error('Confirmar la edición del documento')
console.log('Lectura y edición privada correctas')
const {default:render}=await import('./apps/server/dist/pdf-worker.mjs')
const file=await render({data:check.data,filename:'Prueba.pdf',uploadOrigin:origin,locale:'es',language:'es'})
const content=Buffer.from(await file.arrayBuffer())
if(!content.subarray(0,5).equals(Buffer.from('%PDF-'))||!content.subarray(-64).includes('%%EOF'))throw Error('Comprobar salida PDF')
console.log("Exportador de la app con datos del perfil guardado",content.length,'bytes',createHash("sha256").update(content).digest('hex'))
// Probar persistencia, control de versiones y descarga con los endpoints de la aplicación.
const issues=[]
async function checkStep(label,fn){
  try{await fn()}catch(e){
    issues.push(label)
    console.log("FALLO",label,e.name,e.message.match(/^(?:Operación fallida [0-9]{3}|HTTP [0-9]{3}|Respuesta inesperada|Datos distintos|Versión ausente)$/)?.[0]||'consultar estado')
  }
}
await checkStep('version',async()=>{
  const name="Edicion verificada"
  await call(url+'/versions','POST',{name})
  const versions=await call(url+'/versions')
  if(!JSON.stringify(versions).includes(name))throw Error("Versión ausente")
  console.log("Versión nombrada y localizada")
})
await call('/api/auth/sign-out','POST',{})
cookie=''
await call('/api/auth/sign-in/email','POST',{email:mail,password:pw})
const again=await call(url)
if(again.isPublic||again.data?.basics?.headline!==data.basics.headline)throw Error("Datos distintos")
console.log("Datos privados conservados al volver a entrar")
for(const fmt of ['json','md','docx','odt','pdf']){
  await checkStep(fmt,async()=>{
    const result=await fetch(origin+url+'/exports/'+fmt,{headers:{Origin:origin,'User-Agent':'QA-CV/1.0',cookie},redirect:'manual',signal:AbortSignal.timeout(100000)})
    console.log("Exportación",fmt,result.status,(result.headers.get('content-type')||'').split(';')[0])
    if(result.status!==200)throw Error("HTTP "+result.status)
    const b=Buffer.from(await result.arrayBuffer())
    if(!b.length||b.length>2000000)throw Error("Respuesta inesperada")
    if((fmt==='docx'||fmt==='odt')&&b.toString('ascii',0,2)!=='PK')throw Error("Respuesta inesperada")
    if(fmt==='pdf'&&(!b.subarray(0,5).equals(Buffer.from('%PDF-'))||!b.subarray(-64).includes('%%EOF')))throw Error("Respuesta inesperada")
    if(fmt==='md'||fmt==='json'){
      if(fmt==='json')JSON.parse(b.toString())
      if(!b.toString().includes(data.basics.headline))throw Error("Datos distintos")
    }
    console.log("Archivo verificado",fmt,b.length,createHash('sha256').update(b).digest('hex'))
  })
}
await call('/api/auth/sign-out','POST',{})
console.log("Sesión de ensayo cerrada")
console.log("Incidencias",issues.length,issues.join(' '))
if(issues.length)process.exitCode=5
JS
