// Acepta una carpeta de ensayo o un único documento local de confianza.
// Usa los motores instalados en el directorio actual.
'use strict'
const fs = require('node:fs')
const path = require('node:path')
const {spawnSync} = require('node:child_process')
if (process.argv.length !== 3) {
  console.error('Uso: node convertir.cjs documento.docx|documento.pdf|directorio-de-ensayo')
  process.exit(2)
}
const input = path.resolve(process.argv[2])
function probar(motor, original, destino) {
  const r = spawnSync(process.execPath,['-',original,destino],{
    cwd: process.cwd(), input: '('+motor.toString()+')().then(()=>process.exit(0)).catch(e=>{console.error(e.message);process.exit(1)})',
    encoding:'utf8', timeout:600000, windowsHide:true
  })
  if (r.error || r.status !== 0 || !fs.existsSync(destino)) {
    throw Error((r.error && r.error.message)||r.stderr.slice(-370)||'Falló la prueba')
  }
  console.log(path.basename(destino), fs.statSync(destino).size, 'bytes')
}
async function wordAPdf() {
  const fs = require('node:fs')
  const {LibreOfficeConverter} = require('@matbee/libreoffice-converter/server')
  const wasmLoader = require('./node_modules/@matbee/libreoffice-converter/wasm/loader.cjs')
  const moduleLO = await wasmLoader.createModule({noInitialRun:true,thisProgram:'/instdir/program/soffice'})
  const converter = new LibreOfficeConverter({wasmLoader,includeSystemFonts:false,verbose:false})
  await converter.initializeWithModule(moduleLO)
  const result = await converter.convert(fs.readFileSync(process.argv[2]), {outputFormat:'pdf'},'Ensayo.docx')
  const pdf = Buffer.from(result.data)
  if (pdf.subarray(0,5).toString()!=='%PDF-') throw Error('Falta la cabecera PDF')
  fs.writeFileSync(process.argv[3],pdf,{flag:'wx'})
}
async function pdfAWord() {
  const fs = require('node:fs'), p = require('node:path'), {pathToFileURL} = require('node:url')
  const {PyMuPDF} = await import('@bentopdf/pymupdf-wasm')
  const dir = p.resolve('node_modules/@bentopdf/pymupdf-wasm/assets')
  const tool = new PyMuPDF(dir.replaceAll('\\','/')+'/')
  tool.getAssetPath = name=>name==='pyodide.js'?pathToFileURL(p.join(dir,name)).href:p.join(dir,name).replaceAll('\\','/')
  const sample = new Blob([fs.readFileSync(process.argv[2])],{type:'application/pdf'})
  const result = await tool.pdfToDocx(sample)
  const docx = Buffer.from(await result.arrayBuffer())
  if(docx.subarray(0,2).toString()!=='PK')throw Error('Falta la cabecera DOCX')
  fs.writeFileSync(process.argv[3],docx,{flag:'wx'})
}
function convertir() {
  const info = fs.lstatSync(input)
  if (info.isDirectory()) {
    console.log('Directorio de resultados', input)
    probar(wordAPdf,path.join(input,'Ensayo-paginas.docx'),path.join(input,'Resultado-paginas.pdf'))
    probar(pdfAWord,path.join(input,'Resultado-paginas.pdf'),path.join(input,'Vuelta-paginas.docx'))
    probar(wordAPdf,path.join(input,'Vuelta-paginas.docx'),path.join(input,'Vuelta-paginas.pdf'))
    return
  }
  const ext = path.extname(input).toLowerCase()
  if (!info.isFile() || !['.pdf','.docx'].includes(ext)) throw Error('Se requiere un PDF o DOCX local.')
  const desdePdf = ext === '.pdf'
  const destino = input.slice(0, -ext.length) + (desdePdf ? '-editable.docx' : '-exportado.pdf')
  if (fs.existsSync(destino)) throw Error('La salida ya existe. Se conserva sin cambios.')
  probar(desdePdf ? pdfAWord : wordAPdf, input, destino)
}
try { convertir() } catch (err) { console.error(err.message); process.exitCode=1 }
