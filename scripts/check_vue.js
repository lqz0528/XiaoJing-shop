// Syntax pre-check of .vue files before a full build (seconds instead of minutes): parses the SFC,
// compiles the template and every SCSS block. It is not a substitute for the build itself.
//
// usage (Node 22, from bangongbao-mp-build/):
//   NODE_PATH="$PWD/node_modules" node ../scripts/check_vue.js pages/product/goods.vue ...
//
// Conditional-compilation comments (#ifdef ...) are left as they are, so both branches are checked.
// Only files below the project's src/ are read.
const path = require('path');
const fs = require('fs');
const compiler = require('vue-template-compiler');
const sass = require('sass');
const babel = require('@babel/parser');

const SRC = '/home/bruceleeu/文档/萧靖/bangongbao-mp-build/src';
const UNDER_SRC = SRC + path.sep;

// A path is accepted only when it is a file below SRC; anything else is refused rather than read.
function insideSrc(candidate) {
  const resolved = path.resolve(SRC, candidate);
  return resolved.startsWith(UNDER_SRC) ? resolved : null;
}

let failed = 0;
for (const rel of process.argv.slice(2)) {
  const file = insideSrc(rel);
  if (!file) {
    failed++;
    console.log(`REFUSED ${rel} (not below src)`);
    continue;
  }
  const sfc = compiler.parseComponent(fs.readFileSync(file, 'utf8'), { pad: false });
  const problems = [];
  if (sfc.template) {
    problems.push(...compiler.compile(sfc.template.content, { whitespace: 'condense' }).errors);
  }
  if (sfc.script) {
    try {
      babel.parse(sfc.script.content, {
        sourceType: 'module',
        plugins: ['optionalChaining', 'nullishCoalescingOperator', 'objectRestSpread', 'classProperties'],
      });
    } catch (e) {
      problems.push('script: ' + e.message);
    }
  }
  // "@/x/y.scss" imports resolve below SRC, the way the project's webpack alias does
  const importer = (url) => {
    if (!url.startsWith('@/')) return null;
    if (!insideSrc(url.slice(2))) return null;
    for (const suffix of ['', '.scss', '/index.scss', '.css']) {
      const candidate = insideSrc(url.slice(2) + suffix);
      if (fs.existsSync(candidate) && fs.statSync(candidate).isFile()) return { file: candidate };
    }
    return null;
  };
  sfc.styles.forEach((style, i) => {
    try {
      sass.renderSync({
        data: style.content,
        file,
        includePaths: [path.dirname(file)],
        importer,
        quietDeps: true,
        silenceDeprecations: ['import', 'legacy-js-api'],
      });
    } catch (e) {
      problems.push(`style#${i}: ${e.formatted || e.message}`);
    }
  });
  if (problems.length) {
    failed++;
    console.log(`FAIL ${rel}`);
    for (const p of problems) console.log('   - ' + String(p).split('\n').slice(0, 6).join('\n     '));
  } else {
    console.log(`ok   ${rel}  (template ${sfc.template ? sfc.template.content.length : 0}b, ${sfc.styles.length} style block(s))`);
  }
}
process.exit(failed ? 1 : 0);
