import sharp from 'sharp'; const [,,o,w,...f]=process.argv,W=+w,H=Math.round(W*540/960);
await sharp({create:{width:W*2,height:H*Math.ceil(f.length/2),channels:3,background:'#000'}}).composite(await Promise.all(f.map(async(n,i)=>({input:await sharp(n).resize(W,H).toBuffer(),left:i%2*W,top:(i/2|0)*H})))).jpeg({quality:88}).toFile(o);
