// Common 2026 single-filer comparison model. Annual US dollars. ND brackets from https://www.tax.nd.gov/sites/www/files/documents/forms/individual/2025-iit/28709-form-nd-1es-2026.pdf
const Tax=(()=>{
const costs={"13121":[55599,44906],"17031":[52909,42646],"17119":[44280,36115],"18003":[44497,36994],"19103":[44197,36786],"20173":[42958,35535],"22071":[42206,35548],"23019":[49871,40953],"25025":[69891,55373],"34021":[52812,43713],"34039":[55970,46049],"36001":[50442,41200],"36067":[47543,39045],"36081":[73265,57865],"42027":[50522,41696],"42043":[47734,39564],"48471":[39009,33810],"50023":[49897,41446],"09110":[51691,42256],"06073":[68389,55040],"06065":[59991,49103],"08031":[55384,45533],"06037":[60161,49255],"06059":[75982,59791]}
const cities={"State College, PA":"42027","Boston, MA":"25025","Queens, NY":"36081","New Orleans, LA":"22071","Hartford, CT":"09110","Middletown, PA":"42043","Huntsville, TX":"48471","San Diego, CA":"06073","Chicago, IL":"17031","Orono, ME":"23019","Iowa City, IA":"19103","Northfield, VT":"50023","Riverside, CA":"06065","Ewing, NJ":"34021","Albany, NY":"36001","Edwardsville, IL":"17119","Atlanta, GA":"13121","Wichita, KS":"20173","Syracuse, NY":"36067","Fort Wayne, IN":"18003","Long Beach, CA":"06037","Los Angeles, CA":"06037","Irvine, CA":"06059","Union, NJ":"34039","Denver, CO":"08031"}
const sources={"niu":"https://www.hr.niu.edu/hrs/new-employees/retirement/index.shtml","surs":"https://surs.org/wp-content/uploads/Guide-RSP.pdf#page=13","marist":"https://www.marist.edu/documents/d/guest/benefits-at-a-glance-faculty-2026-#page=1","fed":"https://www.irs.gov/newsroom/irs-releases-tax-inflation-adjustments-for-tax-year-2026-including-amendments-from-the-one-big-beautiful-bill","fica":"https://www.ssa.gov/cola/factsheets/2026.html","rates":"https://taxfoundation.org/data/all/state/state-income-tax-rates-2026/","car":"https://www.ftb.ca.gov/about-ftb/newsroom/tax-news/2026/10.html","ks":"https://ksrevenue.gov/incomebook26.html","ga":"https://dor.georgia.gov/taxes/important-tax-updates","me2":"https://www1.maine.gov/revenue/sites/maine.gov.revenue/files/inline-files/26_1040es_fillable.pdf#page=2","vt2":"https://tax.vermont.gov/sites/tax/files/documents/2026%20Fall%20Symposium%20-%20All%20Slides%20w%20alt%20text.pdf#page=133","nyc":"https://www.tax.ny.gov/forms/html-instructions/2026/it/it201i-2026.htm","nj2":"https://www.nj.gov/treasury/taxation/pdf/other_forms/git-er/m6025-2026.pdf#page=3","il2":"https://www.busfin.uillinois.edu/paying_people/payroll__benefits/understanding_your_paycheck/payroll_deductions","cs3":"https://www.ise.sjsu.edu/up/resources/help/leave-programs-help/index.php","ucs":"https://ucnet.universityofcalifornia.edu/wp-content/uploads/forms/pdf/complete-health-benefits-guide-for-employees.pdf#page=33","ia":"https://revenue.iowa.gov/media/4382/download?inline=#page=2","pa4":"https://employerfacts.com/local-income-tax/pennsylvania/middletown-borough-dauphin-county/","in":"https://www.allencounty.in.gov/251/Local-Income-Taxes","den":"https://www.denvergov.org/files/assets/public/v/4/finance/documents/budget/2026/final-2026-budget-book.pdf#page=80","ma2":"https://www.mass.gov/info-details/paid-family-and-medical-leave-employer-contribution-rates-and-calculator?trk=article-ssr-frontend-pulse_little-text-block","co":"https://leg.colorado.gov/bill_files/84338/download#page=4","nyp":"https://docs.paidfamilyleave.ny.gov/content/main/PressRe/paid-family-leave-2026.jsp","ctp":"https://www.ctpaidleave.org/remit-contributions","mep":"https://www1.maine.gov/paidleave/docs/2026/employers/WhatEmployersNeedtoKnowPremiumsandCountingEmployees.pdf#page=1","vtp":"https://tax.vermont.gov/business/child-care-contribution","pa3":"https://www.pa.gov/agencies/dli/resources/for-employers-and-educators/how-to-file/uc-tax/employee-withholding","ny4":"https://www.tax.ny.gov/pdf/current_forms/it/it2105i.pdf#page=10","ct2":"https://portal.ct.gov/-/media/drs/forms/2026/income/ct-1040-tcs_1226.pdf#page=3","pa":"https://employerfacts.com/local-income-tax/pennsylvania/state-college-borough-centre-county/"}
const el=id=>document.getElementById(id)
const fmt=v=>v==null?'—':Math.round(v).toLocaleString('en-US',{style:'currency',currency:'USD',maximumFractionDigits:0})
const pct=v=>v==null?'—':v.toFixed(1)+'%'
const positive=x=>Math.max(0,x)
function brackets(x,...rates){
 let t=0
 for(let i=0;i<rates.length;i+=2)t+=positive(Math.min(x,rates[i+2]??Infinity)-rates[i])*rates[i+1]/100
 return t
}
function stateTax(s,g){
 const taxable=positive(g-16100)
 switch(s){
 case 'CA':return positive(brackets(g-5900,0,1,11456,2,27157,4,42861,6,59498,8,75197,9.3)-158)
 case 'CO':return taxable*.044
 case 'CT':{
 let t=brackets(g,0,2,10000,4.5,50000,5.5,100000,6)
 const phase=k=>Math.min(250,25*positive(Math.ceil((g-k)/5000)))
 let credit=positive(.10-.01*positive(Math.ceil((g-60000)/500)))
 return (t+phase(56500)+phase(105000))*(1-credit)}
 case 'GA':return (g-15000)*.0499
 case 'IL':return (g-2925)*.0495
 case 'IN':return (g-1000)*.0295
 case 'IA':return positive(taxable*.038-40)
 case 'KS':return brackets(g-12765,0,5.2,23000,5.58)
 case 'LA':return (g-12875)*.03
 case 'MA':return (g-4400-2000)*.05
 case 'ME':return brackets(g-5300-15700*Math.min(1,positive((177250-g)/75000)),0,5.8,27400,6.75,64850,7.15)
 case 'ND':return brackets(taxable,0,0,49575,1.95,250400,2.5)
 case 'NJ':return brackets(g-1000,0,1.4,20000,1.75,35000,3.5,40000,5.525,75000,6.37)
 case 'NY':{
 let x=g-8000,t=brackets(x,0,3.9,8500,4.4,11700,5.15,13900,5.4,80650,5.9)
 return t+Math.min(1,positive((g-107650)/50000))*(x*.059-t)}
 case 'PA':return g*.0307
 case 'TX':case 'FL':case 'NV':case 'TN':case 'WY':case 'SD':case 'NH':return 0
 case 'VT':return brackets(g-13250,0,3.35,50750,6.6,122850,7.6)
 default:return null
 }
}
function living(j){
 const pair=costs[j.costUrl?.split('/').pop()]
 return j.afterTaxNeeds>0?j.afterTaxNeeds:pair&&pair[0]===j.budget&&j.costYear===2026?pair[1]:null
}
function estimate(j,g){
 let v={gross:g||null,expenses:living(j),federal:null,stateIncome:null,local:null,socialSecurity:null,medicare:null,otherPayroll:null,retirement:null,totalTax:null,effectivePct:null,net:null,monthly:null,remaining:null,monthlyRemaining:null,reason:'',localRule:'',payrollRule:''}
 if(!g||g<45000||g>200000)return {...v,reason:g?'Outside $45k–$200k model':'Pay unavailable'}
 const s=j.state,key=j.city+', '+s,cap=Math.min(g,184500)
 const surs=/University of Illinois Chicago|Southern Illinois University|Northern Illinois University/.test(j.school)&&!el('standardSS')?.checked
 const pension=surs?g*.08:0,w=g-pension
 const st=stateTax(s,w)
 if(st==null)return {...v,reason:'State rules pending review'}
 let local=0,rule='No local wage tax modeled'
 if(key==='Queens, NY'||key==='New York, NY'){
 let x=g-8000
 local=positive(brackets(x,0,3.078,12000,3.762,25000,3.819,50000,3.876)-63-21-.00228*(x-12000));rule='NYC resident tax less school credits'
 }else if(key==='Iowa City, IA'){local=st*.04;rule='Iowa City school surtax • 4% of state liability'}
 else if(key==='Fort Wayne, IN'){local=(g-1000)*.0159;rule='Allen County • 1.59%'}
 else if(key==='Denver, CO'){local=69;rule='Denver occupational tax • 12 months'}
 else if(key==='State College, PA'||key==='Middletown, PA'){let r=j.city==='State College'?.0225:.0175;local=g*r+52;rule='Borough earned income '+(r*100).toFixed(2)+'% + $52 services'}
 else if(!Object.hasOwn(cities,key)){
 if(!Number.isFinite(j.localRate)||!Number.isFinite(j.localAnnual)||!j.localSource)return {...v,reason:'Local rules pending review'}
 local=g*j.localRate+j.localAnnual;rule='Reviewed local rate + fixed charges'
 }
 let [extra,label]=({CA:/University of California,|San Diego State University|California State University/.test(j.school)?[0,'UC / CSU • SDI excluded']:[.013*g,'CA disability'],CO:[.0044*cap,'CO FAMLI'],CT:[.005*cap,'CT paid leave'],MA:[.0046*cap,'MA paid leave'],ME:[.005*cap,'ME paid leave'],NY:[Math.min(411.91,.00432*g),'NY paid leave'],NJ:[.00425*Math.min(g,44800)+.0042*Math.min(g,171100),'NJ unemployment, workforce, disability & leave'],PA:[.0007*g,'PA unemployment'],VT:[.0011*g,'VT child care contribution']})[s]||[0,'No additional premium modeled']
 if(j.school==='Marist University'&&s==='NY'){extra+=.60*52;label='NY paid leave + Marist short-term disability'}
 if(el('skipExtra')?.checked){extra=0;label='Optional payroll estimates off'}
 let fed=brackets(w-16100,0,10,12400,12,50400,22,105700,24)
 const ss=surs?0:cap*.062,med=g*.0145,total=fed+st+local+ss+med+extra,net=g-total-pension,rem=v.expenses?net-v.expenses:null
 return {...v,federal:fed,stateIncome:st,local,socialSecurity:ss,medicare:med,otherPayroll:extra,retirement:pension,totalTax:total,effectivePct:100*total/g,net,monthly:net/12,remaining:rem,monthlyRemaining:rem==null?null:rem/12,localRule:rule,payrollRule:label}
}
function breakdown(t,u){
 if(t.reason)return '<small>'+t.reason+'</small>'
 const has=u?.net!=null&&u.gross!==t.gross
 let row=(label,k)=>'<div><span>'+label+'</span><b>'+[t,...(has?[u]:[])].map(a=>k==='effectivePct'?pct(a[k]):fmt(a[k])).join(' / ')+'</b></div>'
 return '<details class=taxdetail><summary>'+fmt(t.net)+(has?' – '+fmt(u.net):'')+'</summary><section><small>Annual estimates · '+(has?'floor / ceiling':'single salary')+'</small>'+
 [['Gross salary','gross'],['Federal','federal'],['State','stateIncome'],['Local','local'],['Social Security','socialSecurity'],['Medicare','medicare'],['Other payroll','otherPayroll'],['Taxes + payroll','totalTax'],['Effective rate','effectivePct'],['SURS pension','retirement'],['Net pay','net'],['Monthly net','monthly'],['Basic expenses','expenses'],['Left per year','remaining'],['Left per month','monthlyRemaining']].map(([label,k])=>row(label,k)).join('')+'<small>'+t.localRule+' · '+t.payrollRule+'</small></section></details>'
}
function csv(j){
 const out={taxModel:2026}
 for(let [suffix,t] of [['Low',estimate(j,j.low)],['High',estimate(j,j.high)]])for(let [k,v] of Object.entries(t))out[k+suffix]=typeof v==='number'?Math.round(v*100)/100:v
 return out
}
return {estimate,living,breakdown,fmt,pct,csv,sources}
})()
