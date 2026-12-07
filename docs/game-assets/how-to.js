"use strict";
const help=document.getElementById('how-to');
function showHelp(){help.showModal();}
document.getElementById('help-open').addEventListener('click',showHelp);
document.getElementById('help-close').addEventListener('click',()=>help.close());
showHelp();
