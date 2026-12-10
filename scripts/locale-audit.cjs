'use strict';
const fs=require('node:fs');
const vm=require('node:vm');
const context=vm.createContext({window:{}});
for(const path of ['dist/i18n.js','dist/locales.js','dist/breeds.js'])vm.runInContext(fs.readFileSync(path,'utf8'),context);
const catalog=vm.runInContext('translations',context);
const keys=new Set();
const fields=['name','country','size','coat','trait','history','fact','work','ears','tail','hair'];
for(const breed of context.window.BREEDS)for(const field of fields)keys.add(breed[field][1]);
for(const path of ['dist/game.js','dist/world.js','dist/explore.js','dist/native.js','dist/park3d.js']){
  const code=fs.readFileSync(path,'utf8');
  for(const matches of code.matchAll(/'([^'\n]*[\p{Script=Han}\p{Script=Hiragana}\p{Script=Katakana}][^'\n]*)'\s*,\s*'([^'\n]+)'/gu))keys.add(matches[2]);
}
const missing=[...keys].map(k=>k.trim()).filter(k=>k&&(!Object.hasOwn(catalog,k)||catalog[k].length!==10||catalog[k].some(text=>!text.trim())));
const gaps=[...new Set(missing)].sort();
console.log('Audited '+keys.size+' extracted interface and breed-text keys; '+gaps.length+' need entries in the other 10 locales.');
if(process.argv.includes('--list'))console.log(gaps.join('\n'));
if(process.argv.includes('--strict')&&gaps.length)process.exitCode=1;
