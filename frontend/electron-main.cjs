// === electron-main.cjs ===
// 📁 Frontend Root Config

const { app, BrowserWindow } = require("electron");
const path = require("path");

function createWindow() {
  const mainWindow = new BrowserWindow({
    width: 1200,
    height: 800,
    webPreferences: {
      nodeIntegration: true,
      contextIsolation: false,
      webSecurity: false,
      allowRunningInsecureContent: true
    },
    icon: path.join(__dirname, "../static/icon.ico"),
  });

  // ✅ Correct path for EXE desktop pointing to frontend/dist
  mainWindow.loadFile(path.join(__dirname, "../frontend/dist/index.html"));

  // mainWindow.webContents.openDevTools(); // Optional
}

app.whenReady().then(createWindow);

app.on("window-all-closed", () => {
  if (process.platform !== "darwin") app.quit();
});

app.on("activate", () => {
  if (BrowserWindow.getAllWindows().length === 0) createWindow();
});