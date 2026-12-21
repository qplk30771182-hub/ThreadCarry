const test=require("node:test"),assert=require("node:assert/strict");
const {parse,carry,archive,mask,unzip}=require("./core");
const node=(parent,text,role="user")=>({parent,message:{author:{role},content:{parts:[text]}}});
const c={title:"a@example.org",current_node:"z",mapping:{a:node(null,"hidden","system"),b:node("a","goal"),x:node("b","wrong"),z:node("b","yes","assistant")}};
const chat=parse(c).chats[0];
test("active path only",()=>{
  assert.deepEqual(chat.messages.map(m=>m.text),["goal","yes"]);
  assert.equal(chat.alternate,1);assert.equal(chat.skipped,1);
});
test("report unsupported and cyclic records",()=>{
  assert.equal(parse([null,{},c,{mapping:{x:node("x","a")},current_node:"x"}]).rejected,3);
});
test("Claude text",()=>assert.equal(parse({chat_messages:[{sender:"human",text:"hi"}]}).chats[0].messages[0].role,"user"));
test("portable JSON round trip",()=>assert.deepEqual(parse(JSON.parse(archive([chat],false))).chats[0].messages,chat.messages));
test("mask before serialization",()=>{
  assert.equal(mask("13812345678 sk-abcdefghijkl"),"[phone] [key]");
  assert.ok(!archive([chat],true).includes("@"));
  assert.ok(!carry(chat,[],c.title,500,true).text.includes("@"));
});
test("keep pinned and recent, omit long middle",()=>{
  const data={messages:[chat.messages[0],{role:"user",text:"b".repeat(900)},chat.messages[1]]};
  const result=carry(data,[0],"test",200,false);
  assert.deepEqual([...result.chosen],[0,2]);assert.ok(result.text.length<=200);
  assert.throws(()=>carry(data,[1],"",200,false));
});
test("ZIP numbered parts",async()=>{
  const parts=await unzip(new Blob([require("fs").readFileSync("fixture.zip")]));
  assert.equal(parts.length,2);assert.equal(parse(parts[1]).chats[0].title,"test1");
});
test("reject invalid zip",async()=>assert.rejects(unzip(new Blob(["broken"]))));
test("merge duplicates but keep edits",()=>{
  const {mergeChats,markdown}=require("./core");
  assert.equal(mergeChats([chat],[chat,{...chat,title:"changed"}]).length,2);
  assert.ok(markdown([chat],true).includes("    [email]"));
});
