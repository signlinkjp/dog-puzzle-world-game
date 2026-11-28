'use strict';
function nativeMessage(action,details={}){
  window.webkit?.messageHandlers?.dogPuzzle?.postMessage({action,...details});
}
function decodeNativeSave(encoded){
  const bytes=Uint8Array.from(atob(encoded),character=>character.charCodeAt(0));
  return JSON.parse(new TextDecoder().decode(bytes));
}
window.dogNativeLifecycle=active=>{
  if(!active){
    persist();
    if(audio?.state==='running')audio.suspend().catch(()=>{});
  } else if(audio&&(save.settings.music||save.settings.sound))audio.resume().catch(()=>{});
};
window.dogNativeImport=encoded=>{
  try{
    const value=decodeNativeSave(encoded);
    if(!value?.clears||typeof value.clears!=='object'||!value?.boards||typeof value.boards!=='object')throw Error();
    applyImportedSave(value);
    persist();
    if(page==='settings')show('settings');
    alert(tr('進捗を取り込みました。','Progress imported.'));
  }catch{window.dogNativeTransferError();}
};
window.dogNativeTransferError=()=>alert(tr('セーブデータを読み書きできませんでした。','Could not read or write the save data.'));
