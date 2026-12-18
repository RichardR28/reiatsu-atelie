const { app, BrowserWindow, Menu, shell, ipcMain, net } = require('electron');
const fs = require('fs');
const { spawn } = require('child_process');
const REPO = 'RichardR28/reiatsu-atelie';
const vnum = v => String(v||'').replace(/^v/i,'').split('.').map(n=>parseInt(n)||0);
const newer = (a,b) => { const x=vnum(a), y=vnum(b); for (let i=0;i<3;i++){ if((x[i]||0)!==(y[i]||0)) return (x[i]||0)>(y[i]||0); } return false; };
const okHost = u => { try { const h=new URL(u).hostname; return /^https:/.test(u) && (h==='github.com'||h.endsWith('.githubusercontent.com')); } catch(e){ return false; } };
ipcMain.handle('rb-upd-check', async () => {
  try {
    const r = await net.fetch(`https://api.github.com/repos/${REPO}/releases/latest`, { headers: { 'Accept': 'application/vnd.github+json', 'User-Agent': 'ReiatsuAtelie' } });
    if (!r.ok) return { ok:false, current: app.getVersion(), error: 'HTTP '+r.status };
    const j = await r.json();
    const a = (j.assets||[]).find(x => /\.exe$/i.test(x.name));
    return { ok:true, current: app.getVersion(), latest: String(j.tag_name||'').replace(/^v/i,''), newer: newer(j.tag_name, app.getVersion()), url: a ? a.browser_download_url : null, size: a ? a.size : 0, notes: String(j.body||'').slice(0,4000), page: j.html_url };
  } catch (e) { return { ok:false, current: app.getVersion(), error: String(e.message||e) }; }
});
ipcMain.handle('rb-upd-install', async (e, url) => {
  if (!okHost(url)) return { ok:false, error:'URL inválida' };
  try {
    const r = await net.fetch(url, { headers: { 'User-Agent': 'ReiatsuAtelie' } });
    if (!r.ok || !r.body) return { ok:false, error:'HTTP '+r.status };
    const total = +r.headers.get('content-length') || 0;
    const file = require('path').join(app.getPath('temp'), 'Reiatsu-Atelie-Setup-update.exe');
    const out = fs.createWriteStream(file);
    const rd = r.body.getReader(); let got = 0, last = 0;
    for (;;) { const { done, value } = await rd.read(); if (done) break; got += value.length; if (!out.write(Buffer.from(value))) await new Promise(res=>out.once('drain',res)); const now=Date.now(); if (now-last>150) { last=now; e.sender.send('rb-upd-prog', got, total); } }
    await new Promise((res, rej) => { out.end(res); out.on('error', rej); });
    e.sender.send('rb-upd-prog', got, total || got);
    spawn(file, [], { detached: true, stdio: 'ignore' }).unref();
    setTimeout(() => app.quit(), 600);
    return { ok:true };
  } catch (err) { return { ok:false, error: String(err.message||err) }; }
});
const path = require('path');
app.setAppUserModelId('com.reiatsu.atelie');
function createWindow() {
  const win = new BrowserWindow({
    width: 1280, height: 860, minWidth: 900, minHeight: 620,
    title: 'Reiatsu Ateliê', icon: path.join(__dirname, 'icon.png'),
    backgroundColor: '#000000', autoHideMenuBar: true,
    titleBarStyle: 'hidden', titleBarOverlay: { color: '#000000', symbolColor: '#ffffff', height: 48 },
    webPreferences: { contextIsolation: true, sandbox: true, preload: path.join(__dirname, 'preload.js') }
  });
  Menu.setApplicationMenu(null);
  ipcMain.on('rb-overlay', (e, color, symbol) => { if (/^#[0-9a-f]{6}$/i.test(color) && /^#[0-9a-f]{6}$/i.test(symbol)) { try { win.setTitleBarOverlay({ color, symbolColor: symbol, height: 48 }); } catch (err) {} } });
  win.loadFile(path.join(__dirname, 'index.html'));
  // links open in the system browser
  win.webContents.setWindowOpenHandler(({ url }) => { if (/^https:\/\//.test(url)) shell.openExternal(url); return { action: 'deny' }; });
  win.webContents.on('will-navigate', (e, url) => { if (!url.startsWith('file://')) { e.preventDefault(); if (/^https:\/\//.test(url)) shell.openExternal(url); } });
}
if(!app.requestSingleInstanceLock()){app.quit()}else{app.on('second-instance',()=>{const w=BrowserWindow.getAllWindows()[0];if(w){if(w.isMinimized())w.restore();w.focus()}});app.whenReady().then(createWindow)}
app.on('window-all-closed', () => app.quit());
