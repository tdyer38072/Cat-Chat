const { app, BrowserWindow, ipcMain, dialog } = require('electron');
const path = require('path');
const { spawn } = require('child_process');

function createWindow(){
  const win = new BrowserWindow({
    width: 1180, height: 740, backgroundColor: '#0f1420',
    webPreferences: { nodeIntegration: true, contextIsolation: false },
    icon: path.join(__dirname, 'icon.png')
  });
  win.loadFile(path.join(__dirname, 'index.html'));
}

ipcMain.handle('pick-folder', async ()=>{
  const res = await dialog.showOpenDialog({ properties:['openDirectory','createDirectory'] });
  if(res.canceled || !res.filePaths || !res.filePaths[0]) return null;
  return { path: res.filePaths[0] };
});

ipcMain.handle('run-legaldocs', async (evt, payload)=>{
  try{
    const pyPath = path.join(__dirname, '..', 'python', 'legaldocs_runner.py');
    const proc = spawn(process.platform === 'win32' ? 'python' : 'python3', [pyPath], { cwd: path.join(__dirname, '..', 'python') });
    return await new Promise((resolve, reject)=>{
      let out=''; let err='';
      proc.stdout.on('data', d=> out += d.toString());
      proc.stderr.on('data', d=> err += d.toString());
      proc.on('close', code=>{
        if(code===0){
          try{ resolve(JSON.parse(out)); }catch(e){ resolve({ ok:false, error:'Bad JSON from runner: '+e.message, raw: out }); }
        } else { resolve({ ok:false, error: err || ('Exited '+code) }); }
      });
      proc.stdin.write(JSON.stringify(payload));
      proc.stdin.end();
    });
  }catch(e){
    return { ok:false, error: e.message };
  }
});

app.whenReady().then(createWindow);
app.on('window-all-closed', ()=>{ if(process.platform!=='darwin') app.quit(); });
app.on('activate', ()=>{ if(BrowserWindow.getAllWindows().length===0) createWindow(); });
