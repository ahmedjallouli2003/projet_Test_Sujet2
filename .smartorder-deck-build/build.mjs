import fs from 'node:fs/promises';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
const root=process.cwd(), tmp=path.join(root,'.smartorder-deck-build');
const runtime=path.join(process.env.USERPROFILE,'.cache/codex-runtimes/codex-primary-runtime/dependencies');
const sk=path.join(process.env.USERPROFILE,'.codex/plugins/cache/openai-primary-runtime/presentations/26.1130.10127/skills/presentations');
process.env.RUNTIME_NODE_MODULES=path.join(runtime,'node/node_modules');
const mod=async f=>import(pathToFileURL(f).href);
const {Presentation,PresentationFile}=await mod(path.join(process.env.RUNTIME_NODE_MODULES,'@oai/artifact-tool/dist/artifact_tool.mjs'));
const {makeSpeakerNotesParagraphs,finalizePresentation}=await mod(path.join(sk,'container_tools/artifact_tool_utils.mjs'));
const {defineLayoutSlot,fillLayoutSlot}=await mod(path.join(sk,'container_tools/native_layout_slots.mjs'));
const deck=Presentation.create({slideSize:{width:1280,height:720}});
const ink='#102E37',muted='#38545D',teal='#007D73',paper='#F5F6F0',white='#FFFFFF',lime='#B9F4C6';
const fontPolicy={basis:'design',families:['Arial']};
const pos=(left,top,width,height)=>({left,top,width,height});
const style=(pt,color=ink,bold=false)=>({typeface:'Arial',fontSize:pt+'pt',color,bold,insets:0,verticalAlignment:'top'});
const layout=deck.layouts.add('Research results');
const master=deck.masters.add('Research master'); layout.setParentLayoutId(master.id);
const title=defineLayoutSlot(layout,{name:'Title',type:'title',index:0,position:pos(68,52,1144,65),style:style(32,ink,true)});
function txt(s,name,v,x,y,w,h,pt,color=ink,bold=false){const b=s.shapes.add({name,geometry:'textbox',position:pos(x,y,w,h),fill:'none',line:{fill:'none',width:0}});b.text=v;b.text.style=style(pt,color,bold);return b}
function rect(s,x,y,w,h,fill){s.shapes.add({geometry:'rect',position:pos(x,y,w,h),fill,line:{fill:'none',width:0}})}
function body(v){const s=deck.slides.add({layoutId:layout.id});s.background.fill=paper;fillLayoutSlot(s,title,v);return s}
function notes(s,cues,sources){s.speakerNotes.text=makeSpeakerNotesParagraphs({cues,sources})}
function block(s,h,v,x,y,w){txt(s,'Panel heading',h,x,y,w,48,23,ink,true);rect(s,x,y+55,w,2,'#ACC7C3');txt(s,'Explanation',v,x,y+78,w,135,19,muted)}
function dataTable(s,rows,widths,x,y,rh){
 const w=widths.reduce((a,b)=>a+b);const t=s.tables.add({rows:rows.length,columns:widths.length,left:x,top:y,width:w,height:rh*rows.length,values:rows,columnWidths:widths});
 t.styleOptions={headerRow:false,bandedRows:false,firstColumn:false};t.borders.assign({fill:paper,width:1,style:'solid'});
 for(let i=0;i<rows.length;i++){t.rows[i].height=rh;for(let j=0;j<widths.length;j++){const c=t.getCell(i,j);c.fill=i===0?ink:i%2?'#E1EDE8':'#EFF3EE';c.text.style={...style(16,i===0?white:ink,i===0),alignment:j?'right':'left',verticalAlignment:'middle',insets:{left:12,right:12,top:8,bottom:8}};}}
}
const base='Smartorder/src/test/java/tn/enis/smartorder/';
let s=deck.slides.add();s.background.fill=ink;
txt(s,'Project', 'SmartOrder',76,85,1050,45,21,lime,true);
txt(s,'Title','Can AI write reliable\nintegration tests?',72,208,1145,210,64,white,true);
rect(s,76,474,86,6,lime);
txt(s,'Subtitle','A comparison with handwritten tests for a Spring Boot order service',76,520,1080,104,26,white);
notes(s,['Consider what a passing test tells us. A useful order test should also fail when the application breaks a business rule.'],['Smartorder/docs/requirements.md','ai-engine/main.py']);
s=body('What should a three-unit order change?');
txt(s,'Subtitle','A generated test starts with 10 units in stock at 19.99 TND each',68,132,1144,48,21,muted);
const col=[{x:68,num:'59.97 TND',h:'Payment',v:'The test expects one charge for the unit price multiplied by three.'},{x:477,num:'7 units',h:'Stock after purchase',v:'The test reloads the product from PostgreSQL and checks the remaining quantity.'},{x:873,num:'1 notice',h:'Confirmation',v:'The order has an ID and CONFIRMED status. The test checks for one notification.'}];
for(const c of col){const w=c.x===873?336:365;txt(s,'Expected value',c.num,c.x,260,w,88,40,teal,true);txt(s,'Panel heading',c.h,c.x,361,w,60,21,ink,true);txt(s,'Verification',c.v,c.x,422,w,150,18,muted)}
notes(s,['Payment and notification use Mockito substitutes. The service and database repositories run together against PostgreSQL 16 in Testcontainers.','A separate insufficient-stock test requests five units when only two are available. It checks that the order table stays empty and that neither external client receives a call.'],[base+'generated/OrderServiceGeneratedIT.java, successfulOrderCreation and insufficientStock',base+'support/IntegrationTestBase.java','Smartorder/docs/interface-contracts.md']);
s=body('How SmartOrder generates and runs a test suite');
const steps=[['Gather project context','The Python analyzer collects selected Java source files, 12 business requirements, interface contracts and the shared test setup.'],['Generate Java tests','A language model uses that context to draft JUnit integration tests. The engine validates the returned files before execution.'],['Run and check the result','Maven runs the tests. The engine checks that the expected methods ran and passed, then records the results and diagnoses failures.']];
for(let i=0;i<steps.length;i++){const y=175+i*150;txt(s,'Step',String(i+1).padStart(2,'0'),70,y,70,55,26,teal,true);txt(s,'Panel heading',steps[i][0],160,y,400,85,23,ink,true);txt(s,'Description',steps[i][1],573,y,625,108,18,muted);if(i<2)rect(s,68,y+112,1144,1,'#ACC7C3')}
notes(s,['The project includes a Streamlit dashboard for generation and evaluation. In experiment EXP-01, Groq hosted the gpt-oss-120b model.'],['ai-engine/analyzer.py, generator.py, validator.py, executor.py and repair_loop.py','ai-engine/dashboard.py','experiments/EXP-01/generation_metadata.json']);
s=body('Both suites passed all 20 repeated runs');
dataTable(s,[['Measure','Handwritten','AI-generated'],['Tests per suite','7','8'],['Successful suite runs','20 / 20','20 / 20'],['Individual tests passed','140 / 140','160 / 160'],['Flaky tests observed','0','0'],['Median run time','27.0 s','26.4 s']],[325,183,188],68,173,62);
txt(s,'Panel heading','What the repeat runs measure',807,187,387,95,23,ink,true);
txt(s,'Interpretation','Each run executes the same suite again. This measures consistency on the unchanged application.',807,300,386,153,19,muted);
txt(s,'Transition','Would either suite catch a change in behavior? The fault injection experiment tests this.',807,471,386,136,17,teal,true);
notes(s,['A flaky test changes outcome across comparable runs. All 300 individual test executions passed in this recorded experiment.','The small difference in median runtime does not establish a speed advantage.'],['experiments/stability_runs/20261209_221524_297635/stability_summary.csv']);
s=body('Both suites caught seven of eight seeded faults');
txt(s,'Subtitle','A fault counts as detected when a test fails for the expected reason',68,133,1142,55,21,muted);
block(s,'Faults both suites caught','Stock stayed unchanged or fell by the wrong amount. Other faults skipped order persistence, sent a duplicate notice or accepted a rejected payment.',68,225,650);
txt(s,'More detected faults','Both suites also caught payment before stock validation and loss of transaction protection.',68,458,650,135,18,muted);
block(s,'One case needs review','Changing the payment amount caused failures in both suites. The evaluator flagged the results for review, so this case remains unresolved.',780,225,425);
notes(s,['The eight-fault run classified five faults as killed, two as invalid and the payment-amount fault as requiring review. Later individual runs confirmed detection of both initially invalid stock faults. Count each distinct fault once.'],['experiments/mutation_runs/20261209_212433_255025/mutation_results.csv, F01–F08','experiments/mutation_runs/20261209_214307_130040/mutation_results.csv, F01','experiments/mutation_runs/20261210_014516_670279/mutation_results.csv, F07']);
s=body('The engine repaired five of six test defects');
txt(s,'Subtitle','The repair benchmark introduced one defect at a time into test code',68,132,1144,54,21,muted);
block(s,'Five repairs in one attempt each','The engine fixed a missing test base class, an invalid service method and a bad Java import. It also corrected an entity getter and an enum constant.',68,235,560);
block(s,'One case for human review','An incorrect assertion encoded the wrong business expectation. The engine flagged it for review before attempting a repair.',684,235,520);
rect(s,68,513,1144,2,'#ACC7C3');
txt(s,'Integrity checks','Repair checks preserve the original test method names and reject changes that reduce the assertion count.',68,546,1120,100,19,teal,true);
notes(s,['The benchmark records the review outcome as the expected result for R06. A human can compare the disputed assertion with the documented business rule.'],['experiments/repair_runs/repair_benchmark.csv, cases R01–R06','ai-engine/repair_loop.py, verify_repair_integrity']);
s=body('What the SmartOrder experiments establish');
txt(s,'Finding','Both suites caught the same seven faults, including duplicate confirmations and incorrect stock updates.',68,162,1100,170,35,teal,true);
block(s,'Where it worked','The tests checked database state after an order and verified calls to payment and notification services. These checks exposed faults across service boundaries.',68,382,548);
block(s,'What remains open','The evidence covers one order service and eight chosen faults. The payment-amount case still needs investigation, and other applications remain untested here.',673,382,535);
notes(s,['Repeated execution addresses flakiness. Fault injection addresses whether a suite detects specific changed behaviors. Both results help interpret the comparison.'],['Smartorder/docs/requirements.md','experiments/stability_runs/20261209_221524_297635/stability_summary.csv','experiments/mutation_runs/20261209_212433_255025/mutation_results.csv and the F01 and F07 reruns']);
await fs.mkdir(tmp,{recursive:true});const out=path.join(root,'presentations');await fs.mkdir(out,{recursive:true});
const candidate=path.join(tmp,'draft.pptx');await(await PresentationFile.exportPptx(deck)).save(candidate);
for(const [i,slide] of deck.slides.items.entries()){const png=await deck.export({slide,format:'png',scale:0.8});await fs.writeFile(path.join(tmp,'slide'+(i+1)+'.png'),new Uint8Array(await png.arrayBuffer()));}
const final=path.join(out,'SmartOrder project presentation.pptx');
await finalizePresentation({workspaceDir:root,candidatePath:candidate,finalPath:final,pythonExecutable:path.join(runtime,'python/python.exe'),integrityValidatorPath:path.join(sk,'container_tools/inspect_presentation_package_integrity.py'),layoutValidatorPath:path.join(sk,'container_tools/inspect_presentation_layout_geometry.py'),layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-bullet-geometry','--require-native-table-slide','4'],requiredNativeTableOwnerSlides:[4],fontPolicy,verifyArtifactToolImport:true,receiptPath:path.join(tmp,'final-validation.json')});console.log(final);


