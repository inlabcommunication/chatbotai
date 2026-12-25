// Guida da sola su strade vere: node strumenti/prove/guida.mjs '{"da":[-177,-226],"a":[600,2230],"auto":"maggiolina"}'
import { pagina } from './pagina.mjs'; const o = JSON.parse(process.argv[2] || '{"da":[-177,-226],"a":[600,2230]}'), p = await pagina('app/prova-guida.js', { attesa: 118000 });
console.log(JSON.stringify(await p.P.evaluate(o => window.guida(o), o))); for (const e of p.errori.slice(0, 4)) console.log(e.slice(0, 400)); await p.chiudi(); process.exit(0);
