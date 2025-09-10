// CAT CHAT Mascot Assets Helper 
// Auto-generated from ClaudeDocs integration 
 
import React from 'react'; 
 
const MascotAssets = { 
  // Mascot asset paths 
  catChatOrange: '/assets/mascots/cat_chat_orange/', 
  firebotRed: '/assets/mascots/firebot_red/', 
  pyrobotMech: '/assets/mascots/pyrobot_mech/', 
 
  // Helper function to get mascot path 
  getMascotPath: (mascot, filename = 'icon.png') => { 
    return `${MascotAssets[mascot]}${filename}`; 
  } 
}; 
 
export default MascotAssets; 
