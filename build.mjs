import {gzipSync} from 'node:zlib'
import {buildSync} from 'esbuild'
import {readFileSync,writeFileSync} from 'node:fs'
const model=file=>gzipSync(readFileSync(new URL('./Resources/models/'+file,import.meta.url)),{level:9}).toString('base64')
const js=buildSync({entryPoints:['src/web/camera.js'],bundle:true,minify:true,write:false}).outputFiles[0].text
const license=readFileSync('node_modules/three/LICENSE','utf8')
const page=readFileSync('src/web/page.html','utf8')
 .replace(/src="(\w+\.webp)"/g,(_,file)=>`src="data:image/webp;base64,${readFileSync('Resources/'+file,'base64')}"`)
 .replace('/*MODEL*/',model('TC-1.glb')).replace('/*T3*/',model('T3.glb')).replace('/*RX1*/',model('RX1.glb')).replace('/*XPAN*/',model('XPan.glb'))
 .replace('/*BUNDLE*/',()=> '/*'+license+'*/\n'+js)
writeFileSync('index.html',page)
