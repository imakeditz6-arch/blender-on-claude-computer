// Bundles the game into one offline HTML file: racing/apex_velocity.html
import * as esbuild from 'esbuild';
import fs from 'fs';

const r = await esbuild.build({
  entryPoints: ['src/main.js'], bundle: true, minify: true, format: 'iife', target: ['es2020'],
  loader: { '.glb': 'binary' }, write: false, legalComments: 'none',
});
let js = r.outputFiles[0].text.replace(/<\/script/gi, '<\\/script');
const html = fs.readFileSync('index.html', 'utf8');
const i = html.indexOf('/*GAME*/');
const out = html.slice(0, i) + js + html.slice(i + 8);
fs.writeFileSync('../apex_velocity.html', out);
console.log('apex_velocity.html', (out.length / 1048576).toFixed(2), 'MB');
