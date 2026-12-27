import {gzipSync} from 'node:zlib'
import {buildSync} from 'esbuild'
import {readFileSync,writeFileSync} from 'node:fs'
const model=gzipSync(readFileSync('TC-1.glb'),{level:9}).toString('base64')
const js=buildSync({entryPoints:['camera.js'],bundle:true,minify:true,write:false}).outputFiles[0].text
const license=readFileSync('node_modules/three/LICENSE','utf8')
writeFileSync('index.html',readFileSync('page.html','utf8').replace('/*MODEL*/',model).replace('/*BUNDLE*/',()=> '/*'+license+'*/\n'+js))
