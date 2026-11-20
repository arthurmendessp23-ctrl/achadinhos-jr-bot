const {test}=require('node:test');
const assert=require('node:assert/strict');
const {sendOffer,PreflightError}=require('./sender.cjs');
function setup(){
 const calls=[];const value={revision:'a'.repeat(32),request_id:'b'.repeat(32)+':'+ 'c'.repeat(32),recipient:'123456789@g.us',message:'Produto R$ 10 https://shopee.com.br/product/1/2'};
 const entry={revision:value.revision,ready:true,client:{getState:async()=> 'CONNECTED',getChatById:async id=>({id:{_serialized:id},isGroup:true}),sendMessage:async(...args)=>{calls.push(args);return {id:{}};}}};
 return {calls,value,entry};
}
test('text dispatch preserves content and rejects duplicate attempt',async()=>{
 const {entry,value,calls}=setup();assert.equal(await sendOffer(entry,value),'sent');
 assert.equal(calls[0][0],value.recipient);assert.equal(calls[0][1],value.message);
 await assert.rejects(sendOffer(entry,value));assert.equal(calls.length,1);
});
test('stale revision, private recipient, read-only group and disconnection cannot send',async()=>{
 for(const mutate of [x=>x.value.revision='d'.repeat(32),x=>x.value.recipient='123456789@c.us',x=>x.entry.client.getState=async()=> 'DISCONNECTED',x=>x.entry.client.getChatById=async id=>({id:{_serialized:id},isGroup:true,isReadOnly:true})]){
  const x=setup();mutate(x);await assert.rejects(sendOffer(x.entry,x.value));assert.equal(x.calls.length,0);
 }
});
test('ambiguous provider exception is never automatically repeated',async()=>{
 const x=setup();let attempts=0;x.entry.client.sendMessage=async()=>{attempts++;throw Error('uncertain')};
 await assert.rejects(sendOffer(x.entry,x.value),error=>!(error instanceof PreflightError));
 await assert.rejects(sendOffer(x.entry,x.value));assert.equal(attempts,1);
});
test('group lookup rejection is distinct from a send with unknown result',async()=>{
 const x=setup();
 x.entry.client.getChatById=async()=>{throw Error('private provider details')};
 await assert.rejects(sendOffer(x.entry,x.value),error=>error instanceof PreflightError&&error.message==='lookup_failed');
 assert.equal(x.calls.length,0);
});
test('read-only chat is reported separately and never reaches sendMessage',async()=>{
 const x=setup();
 x.entry.client.getChatById=async id=>({id:{_serialized:id},isGroup:true,isReadOnly:true});
 await assert.rejects(sendOffer(x.entry,x.value),error=>error instanceof PreflightError&&error.message==='read_only');
 assert.equal(x.calls.length,0);
});
test('PNG uses caption without mutating commercial message',async()=>{
 const x=setup();x.value.media='iVBORw0KGgoAAA==';
 class Media{constructor(mime,data){this.mime=mime;this.data=data;}}
 await sendOffer(x.entry,x.value,Media);assert.equal(x.calls[0][1].mime,'image/png');assert.equal(x.calls[0][2].caption,x.value.message);
});
