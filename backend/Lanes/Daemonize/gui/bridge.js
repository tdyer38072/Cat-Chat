const { ipcRenderer, shell } = require('electron');

let saveDir = null;
const el = (id)=>document.getElementById(id);
const runBtn = el('runBtn');
const folderBtn = el('folderBtn');
const working = el('working');
const preview = el('preview');
const upgradeBtn = el('upgradeBtn');

folderBtn.addEventListener('click', async ()=>{
  const res = await ipcRenderer.invoke('pick-folder');
  if(res && res.path){ saveDir = res.path; folderBtn.textContent = 'Folder: ' + res.path; }
});

upgradeBtn.addEventListener('click', ()=>{
  const url = el('upgrade_url').value || process.env.FLAMEWRITER_UPGRADE_URL || 'https://www.lookahcat.com';
  shell.openExternal(url);
});

runBtn.addEventListener('click', async ()=>{
  runBtn.disabled = true; working.style.display = 'inline-block';
  const payload = {
    task: el('task').value,
    language: el('language').value,
    policy_type: el('policy_type').value,
    text: el('text').value,
    tone: el('tone').value,
    output_format: el('output_format').value,
    output_dir: saveDir || './output',
    upgrade_url: el('upgrade_url').value
  };
  const res = await ipcRenderer.invoke('run-legaldocs', payload);
  working.style.display = 'none'; runBtn.disabled = false;
  if(res && res.ok){
    preview.textContent = res.preview + '\n\nSaved: ' + res.output;
  }else{
    preview.textContent = 'Error: ' + (res && res.error ? res.error : 'Unknown error');
  }
});
