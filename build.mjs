import {gzipSync} from 'node:zlib'
import {buildSync} from 'esbuild'
import {readFileSync,writeFileSync} from 'node:fs'
const model=file=>gzipSync(readFileSync(file),{level:9}).toString('base64')
const js=buildSync({entryPoints:['camera.js'],bundle:true,minify:true,write:false}).outputFiles[0].text
const license=readFileSync('node_modules/three/LICENSE','utf8')
writeFileSync('index.html',readFileSync('page.html','utf8').replace('/*MODEL*/',model('TC-1.glb')).replace('/*T3*/',model('T3.glb')).replace('/*RX1*/',model('RX1.glb')).replace('/*BUNDLE*/',()=> '/*'+license+'*/\n'+js))
