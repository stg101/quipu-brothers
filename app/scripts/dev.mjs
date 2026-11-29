import { spawn } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import path from 'node:path';

const root = fileURLToPath(new URL('../', import.meta.url));
const processes = [];
let stopping = false;
function stop(code = 0) {
  if (stopping) return;
  stopping = true;
  processes.forEach(child => child.kill('SIGTERM'));
  process.exitCode = code;
}
for (const [command, args] of [
  ['python3', ['demo/server.py']],
  [process.execPath, [path.join(root, 'node_modules/vite/bin/vite.js'), ...(process.argv.includes('--preview') ? ['preview'] : [])]],
]) {
  const child = spawn(command, args, { cwd: root, stdio: 'inherit' });
  processes.push(child);
  child.on('error', error => { console.error(error.message); stop(1); });
  child.on('exit', code => { if (!stopping) stop(code || 0); });
}
process.on('SIGINT', () => stop());
process.on('SIGTERM', () => stop());
