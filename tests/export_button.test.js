const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const html = fs.readFileSync(path.join(__dirname,'../resources/export_button.html'),'utf8');
const js = html.split('<script>')[1].split('</script>')[0];
new vm.Script(js);
const logic = {};
vm.runInNewContext(js.split('(function ()')[0],logic);
const rows = ['结构件 M3','螺母','Screw M3','螺钉','Washer'].map((n,i)=>[i,n,n+'.stl']);

test('keywords match names, not suffixes, and ignore unchecked rows',()=>{
  const copy = rows.map(r=>r.slice());
  copy[3][2]=null;
  copy[0][2]='screw.stl';
  assert.deepEqual(logic.matches(copy,'螺母、screw，螺钉'),[false,true,true,false,false]);
  assert.deepEqual(logic.matches(copy,' , '),copy.map(()=>false));
});

test('range selection works in both directions and resets without an anchor',()=>{
  assert.deepEqual(logic.toggleRange(rows,1,3,false,true),[true,false,false,false,true]);
  assert.deepEqual(logic.toggleRange(rows,3,1,false,true),[true,false,false,false,true]);
  assert.deepEqual(logic.toggleRange(rows,-1,3,false,true),[true,true,true,false,true]);
  assert.deepEqual(logic.toggleRange(rows,1,3,false,false),[true,true,true,false,true]);
});

function mount(hash='') {
  function element() {
    return {
      dataset:{}, children:[], classList:{ toggle(){} }, style:{},
      addEventListener(key,fn) { this[key]=fn; },
      setAttribute(){}, focus(){}, select(){},
      append(...kids) { this.children.push(...kids); },
      replaceChildren(fragment) { this.children=fragment.children; }
    };
  }
  const elements={}, pending=[], timers=[], window={};
  const document={
    documentElement:{}, createElement:element, createDocumentFragment:element,
    getElementById:id=>elements[id]??=element()
  };
  const adsk={fusionSendData(action,data) {
    return new Promise((resolve,reject)=>pending.push({resolve,reject,action,data:JSON.parse(data)}));
  }};
  vm.runInNewContext(js,{window,document,location:{hash},adsk,setTimeout:fn=>timers.push(fn)});
  return {el:elements,handle:window.fusionJavaScriptHandler.handle,pending,timers};
}

const ready=JSON.stringify({revision:1,rows,valid:true});
const tick=()=>new Promise(resolve=>setImmediate(resolve));

test('lost response, reselection, late response and failed export recover in Chinese',async()=>{
  const {el,handle,pending,timers}=mount('#zh-CN');
  pending.shift().resolve(ready);
  await tick();
  const button=el.exportButton;
  assert.equal(button.textContent,'导出选中部件');
  button.onclick();
  button.onclick();
  assert.equal(button.textContent,'正在导出…');
  assert.equal(pending.length,1);
  assert.ok(button.disabled);
  handle('reset_selection',ready);
  assert.equal(button.disabled,false);
  button.onclick();
  pending.shift().resolve(ready);
  await tick();
  assert.ok(button.disabled);
  pending.shift().reject(Error('bridge unavailable'));
  await tick();
  timers.shift()();
  const request=pending.shift();
  assert.equal(request.action,'list_ready');
  request.resolve(ready);
  await tick();
  assert.equal(button.disabled,false);
  assert.equal(button.textContent,'导出选中部件');
});

test('preview first, confirm exclusion, then undo without changing roots',async()=>{
  const {el,pending}=mount();
  pending.shift().resolve(ready);
  await tick();
  el.bulk.onclick();
  assert.equal(el.apply.textContent,'Exclude 3');
  assert.ok(el.exportButton.disabled);
  assert.equal(pending.length,0);
  el.apply.onclick();
  const change=pending.shift();
  assert.deepEqual(change.data,{revision:1,excluded:[1,2,3]});
  const updated=rows.map(([p,n,f],i)=>[p,n,i>0&&i<4?null:f]);
  change.resolve(JSON.stringify({revision:2,rows:updated,valid:true}));
  await tick();
  assert.equal(el.count.textContent,'Selected 2 / 5');
  assert.ok(el.all.indeterminate);
  el.undo.onclick();
  assert.deepEqual(pending.shift().data,{revision:2,excluded:[]});
});

test('scope badges, mode change and filters use only the current occurrence name',async()=>{
  const {el,handle,pending}=mount('#zh-CN');
  const own=['Screw assembly:1+Case:1','Case','Case_V1.stl','own',2];
  const bolt=['Screw assembly:1+Bolt:1','Bolt','Bolt_V1.stl','part',1];
  pending.shift().resolve(JSON.stringify({revision:1,whole:false,valid:true,rows:[own,bolt]}));
  await tick();
  assert.equal(el.list.children[0].children[2].textContent,'自身实体 ×2');
  el.bulk.onclick();
  assert.equal(el.apply.textContent,'排除 1 项');
  handle('list_state',JSON.stringify({revision:2,whole:true,valid:true,rows:[[...own.slice(0,3),'whole',3]]}));
  assert.equal(el.list.children[0].children[2].textContent,'整体 ×3');
  assert.equal(el.filter.hidden,true);
  assert.equal(el.count.textContent,'已勾选 1 / 1');
  assert.equal(el.undo.disabled,true);
});
