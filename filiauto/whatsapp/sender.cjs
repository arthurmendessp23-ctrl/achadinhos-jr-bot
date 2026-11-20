// No HTTP endpoint. Caller supplies a backend-authorized, fenced job over private stdio.
async function sendOffer(entry, value, MessageMedia) {
  if(!entry||entry.revision!==value.revision||!entry.ready||entry.stopped)throw Error('disconnected');
  if(!/^[a-f0-9]{32}:[a-f0-9]{32}$/.test(value.request_id||''))throw Error('invalid_request');
  entry.attempted ||= new Set();
  if(entry.attempted.has(value.request_id)||entry.attempted.size>=10000)throw Error('already_attempted');
  entry.attempted.add(value.request_id);
  if(!/^[0-9-]{5,80}@g\.us$/.test(value.recipient||'')||typeof value.message!=='string'||!value.message.trim()||value.message.length>3000)throw Error('invalid_message');
  if(await entry.client.getState()!=='CONNECTED')throw Error('disconnected');
  const chat=await entry.client.getChatById(value.recipient);
  if(!chat.isGroup||chat.isReadOnly||chat.id._serialized!==value.recipient||entry.stopped)throw Error('group_unavailable');
  let result;
  if(value.media){
    if(typeof value.media!=='string'||value.media.length>6_666_668||!/^iVBORw0KGgo[A-Za-z0-9+/=]+$/.test(value.media))throw Error('invalid_media');
    result=await entry.client.sendMessage(value.recipient,new MessageMedia('image/png',value.media,'oferta.png'),{caption:value.message,sendSeen:false});
  }else result=await entry.client.sendMessage(value.recipient,value.message,{sendSeen:false,linkPreview:false});
  if(!result?.id)throw Error('unknown');
  // A returned message object is not proof of recipient delivery/read.
  return 'sent';
}
module.exports={sendOffer};
