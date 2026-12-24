cd /home/user/chatbotai/game
O=/opt/lavoro/materiali2/prove
J='js:(()=>{let n=0;G.scena.traverse(m=>{const a=m.geometry?.attributes;if(!a?.strato||!a.pesi||m.material?.name!=="paese")return;const s=a.strato,p=a.pesi;for(let i=0;i<s.count;i++){const v=s.getX(i);if(v>12.5&&v<17.5){p.array[i*4+1]=LV;n++}}p.needsUpdate=true});const f=window.foto,X=-207.9,Z=-396;window.foto=()=>{const y=G.T.quota(X,Z)+1.9;return f({cam:[X,y,Z],a:[X-1.2,y+1.6,Z+10],fov:58,passa:false})};return n})()'
for c in media:150 alta:255 bassa:80; do q=${c%:*}; node strumenti/scena.mjs $O/g_$q "{\"q\":\"$q\",\"x\":-207.9,\"z\":-388,\"r\":0,\"ora\":15.5,\"w\":1080,\"h\":620,\"moduli\":[\"meteo\"]}" "${J/LV/${c#*:}}" foto; done
echo FINE
