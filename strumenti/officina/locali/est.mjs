import { io } from '/home/user/chatbotai/game/strumenti/impacca.mjs'; import { readFileSync, writeFileSync } from 'node:fs'; 
import {createRequire} from 'node:module'; const sharp=createRequire('/home/user/chatbotai/game/strumenti/impacca.mjs')('sharp');
const x=await io(), d=await x.readBinary(Buffer.from(JSON.parse(readFileSync('/home/user/chatbotai/game/risorse/arredo/citta.json')).dati,'base64'));
for(const m of d.getRoot().listMaterials()){const t=m.getBaseColorTexture();console.log(m.getName(),t?.getSize(),m.getAlphaMode()); if(m.getName()=='foglie'){writeFileSync('/opt/lavoro/locali/tex/foglie.webp',t.getImage());await sharp(Buffer.from(t.getImage())).flatten({background:'#88f'}).toFile('/opt/lavoro/locali/tex/foglie.png')}}
const M=['marmo','pietra_liscia','legno','lamiera','ferro','cementine','cemento','cotto','tufo','cordolo'];
await sharp({create:{width:1280,height:512,channels:3,background:'#000'}}).composite([...await Promise.all(M.map(async(n,i)=>({input:await sharp(`/home/user/chatbotai/game/risorse/materiali/${n}_c.webp`).resize(256,256).png().toBuffer(),left:i%5*256,top:(i/5|0)*256})))]).jpeg().toFile('/opt/lavoro/locali/tex/mat.jpg');
