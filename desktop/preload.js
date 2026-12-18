const { contextBridge, ipcRenderer } = require('electron');
contextBridge.exposeInMainWorld('rbWin', { overlay: (color, symbol) => ipcRenderer.send('rb-overlay', String(color), String(symbol)) });
contextBridge.exposeInMainWorld('rbUpd', {
  check: () => ipcRenderer.invoke('rb-upd-check'),
  install: url => ipcRenderer.invoke('rb-upd-install', String(url)),
  onProgress: cb => { ipcRenderer.removeAllListeners('rb-upd-prog'); ipcRenderer.on('rb-upd-prog', (e, got, total) => cb(got, total)); }
});
