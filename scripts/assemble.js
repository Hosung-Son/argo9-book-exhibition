// Vercel build step: assemble dist/ from source files.
// Large files are uploaded in <90KB parts (name.ext.part000, .part001, ...)
// because the deployment API call used here cannot carry them in one argument.
// This script joins the parts back into the original files.
const fs = require('fs');
const path = require('path');

const root = process.cwd();
const dist = path.join(root, 'dist');
const include = ['index.html', 'data', 'assets', 'README.md', 'AGENTS.md', 'docs'];

fs.rmSync(dist, {recursive: true, force: true});

function walk(src, rel) {
  const st = fs.statSync(src);
  if (st.isDirectory()) {
    for (const name of fs.readdirSync(src).sort()) walk(path.join(src, name), path.join(rel, name));
    return;
  }
  const m = rel.match(/^(.*)\.part(\d{3})$/);
  const destRel = m ? m[1] : rel;
  const dest = path.join(dist, destRel);
  fs.mkdirSync(path.dirname(dest), {recursive: true});
  if (m && m[2] !== '000') fs.appendFileSync(dest, fs.readFileSync(src));
  else fs.writeFileSync(dest, fs.readFileSync(src));
}

for (const item of include) {
  const src = path.join(root, item);
  if (fs.existsSync(src)) walk(src, item);
}
console.log('assembled dist/');
