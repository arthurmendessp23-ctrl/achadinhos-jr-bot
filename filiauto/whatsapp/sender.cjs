// No HTTP endpoint. Caller supplies a backend-authorized, fenced job over private stdio.
class PreflightError extends Error {}

async function sendOffer(entry, value, MessageMedia) {
  if(!entry||entry.revision!==value.revision||!entry.ready||entry.stopped)throw new PreflightError('disconnected');
  if(!/^[a-f0-9]{32}:[a-f0-9]{32}$/.test(value.request_id||''))throw new PreflightError('invalid_request');
  entry.attempted ||= new Set();
  if(entry.attempted.has(value.request_id)||entry.attempted.size>=10000)throw Error('already_attempted');
  entry.attempted.add(value.request_id);
  if(!/^[0-9-]{5,80}@g\.us$/.test(value.recipient||'')||typeof value.message!=='string'||!value.message.trim()||value.message.length>3000)throw new PreflightError('invalid_message');
  if(await entry.client.getState().catch(()=>null)!=='CONNECTED')throw new PreflightError('disconnected');
  await checkGroup(entry,value.recipient);
  let result;
  if(value.media){
    if(typeof value.media!=='string'||value.media.length>6_666_668||!/^iVBORw0KGgo[A-Za-z0-9+/=]+$/.test(value.media))throw new PreflightError('invalid_media');
    result=await entry.client.sendMessage(value.recipient,new MessageMedia('image/png',value.media,'oferta.png'),{caption:value.message,sendSeen:false});
  }else result=await entry.client.sendMessage(value.recipient,value.message,{sendSeen:false,linkPreview:false});
  if(!result?.id)throw Error('unknown');
  // A returned message object is not proof of recipient delivery/read.
  return 'sent';
}
async function checkGroup(entry,recipient){
  const chat=await entry.client.getChatById(recipient).catch(()=>{throw new PreflightError('lookup_failed');});
  if(!chat)throw new PreflightError('no_group');
  if(!chat.isGroup)throw new PreflightError('not_group');
  if(chat.id?._serialized!==recipient)throw new PreflightError('different_group');
  if(chat.isReadOnly) {
    // whatsapp-web.js maps the group's "announce" setting to isReadOnly.
    // Ask the same Web model whether the linked account is allowed to post.
    const restriction=await entry.client.pupPage?.evaluate((id)=>{
      const group=window.require('WAWebCollections').Chat.get(id);
      if(!group?.groupMetadata) return 'permission_unverified';
      if(group.isReadOnly===true) return 'read_only';
      const admin=group.iAmAdmin?.();
      if(group.groupMetadata.announce===true && admin===false) return 'read_only';
      if(group.isReadOnly===false && (admin===true || group.groupMetadata.announce===false)) return 'ready';
      return 'permission_unverified';
    },recipient).catch(()=>null);
    if(restriction!=='ready')throw new PreflightError(restriction==='read_only'?'read_only':'permission_unverified');
  }
  if(entry.stopped)throw new PreflightError('disconnected');
}
module.exports={sendOffer,PreflightError,checkGroup};
