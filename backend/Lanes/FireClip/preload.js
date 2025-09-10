
const { contextBridge, ipcRenderer } = require('electron');
const fs = require('fs');
const path = require('path');

contextBridge.exposeInMainWorld("fireclipAPI", {
  saveJobFile: (filename, jobData) => {
    const jobPath = path.join(__dirname, "..", "ingest", filename);
    fs.writeFileSync(jobPath, JSON.stringify(jobData, null, 2), "utf-8");
  },
  selectFolder: () => {
    return ipcRenderer.invoke('select-folder');
  }
});
