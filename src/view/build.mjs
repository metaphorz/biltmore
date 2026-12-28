import esbuild from 'esbuild'
import fs from 'fs'
fs.mkdirSync('dist', { recursive: true }); const min = !process.argv.includes('--dev')
await esbuild.build({ entryPoints: { w: 'src/view/w.js', dev: 'src/view/dev.js', ...(fs.existsSync('src/view/main.js') ? { app: 'src/view/main.js' } : {}) }, bundle: true, outdir: 'dist', format: 'iife', minify: min, target: 'es2022', logLevel: 'warning' })
fs.writeFileSync('dist/dev.html', '<!DOCTYPE html><meta charset=utf-8><title>dev</title><style>body{margin:0;background:#111}</style><canvas id=c></canvas><script src=dev.js></script>'); if (fs.existsSync('src/view/index.html')) fs.copyFileSync('src/view/index.html', 'dist/index.html')
