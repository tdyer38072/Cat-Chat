import React, { useState, useEffect } from 'react';
import { driveList, driveDownload as downloadDrive } from '../../utils/api.js';

export default function DriveBrowser() {
  const [files, setFiles] = useState([]);
  const [folderId, setFolderId] = useState('HQ_Drop');
  const [status, setStatus] = useState('');

  useEffect(() => {
    async function fetchFiles() {
      const res = await driveList(folderId);
      if (res.files) {
        setFiles(res.files);
      } else {
        setStatus('Error: ' + (res.error || 'Unable to load files.'));
      }
    }
    fetchFiles();
  }, [folderId]);

  async function handleDownload(fileId, fileName) {
    try {
      const result = await downloadDrive(fileId);
      const blob = new Blob([atob(result.data)], { type: result.mime || 'application/octet-stream' });
      const link = document.createElement('a');
      link.href = URL.createObjectURL(blob);
      link.download = fileName;
      link.click();
    } catch (e) {
      setStatus('Error: ' + (e.message || e));
    }
  }

  return (
    <div style={{marginTop:20, padding:10, border:'1px solid #ccc'}}>
      <h4>Drive Browser</h4>
      <div style={{marginBottom:8}}>
        <input
          value={folderId}
          onChange={e => setFolderId(e.target.value)}
          placeholder="Folder ID or alias"
          style={{width:'60%'}}
        />
      </div>
      {Array.isArray(files) && Array.isArray(files) && files.map(file => (
        <div key={file.id} style={{marginBottom:5}}>
          <span>{file.name}</span>
          <button style={{marginLeft:10}} onClick={() => handleDownload(file.id, file.name)}>Download</button>
        </div>
      ))}
      {status && <div style={{marginTop:8}}>{status}</div>}
    </div>
  );
}