#!/usr/bin/env python3
"""Generate crawlable career pages. Run from any directory; no dependencies."""
from pathlib import Path
import json, html, re, hashlib
from xml.sax.saxutils import escape
ROOT=Path(__file__).resolve().parents[1]
DATA=json.loads((ROOT/'data/careers.json').read_text())
BASE='https://anesshusseinali.com'
E=html.escape
PAGES={}
def link(path,label,cls=''):
 return f'<a class="{cls}" href="{path}">{label}</a>'
def section(title,body,id=None):
 key=id or re.sub(r'[^a-z0-9]+','-',title.lower()).strip('-')
 return f'<section class="article-section" id="{key}"><h2>{title}</h2>{body}</section>'
def cards(items):
 return '<div class="guide-grid">'+''.join(f'<a class="guide-card" href="/careers/{x["slug"]}/"><span class="kicker">{E(x["category"])}</span><h3>{E(x["title"])}</h3><p>{E(x["description"])}</p><span class="card-foot">Read the guide · {x.get("minutes",6)} min</span></a>' for x in items)+'</div>'
def faqs(items):
 return section('Questions people ask','<div class="faq-list">'+''.join(f'<details><summary>{E(q)}</summary><p>{E(a)}</p></details>' for q,a in items)+'</div>','questions') if items else ''
def sources(items):
 return section('Sources & further reading','<ul class="source-list">'+''.join(f'<li><a href="{E(url,quote=True)}" target="_blank" rel="noopener noreferrer">{E(label)}</a></li>' for label,url in items)+'<li><a href="/careers/employer-careers-links/">Official bank, investment manager and hedge fund careers links</a></li></ul>','sources')
def citynav(active=''):
 return '<nav class="city-nav" aria-label="Explore finance careers by city">'+''.join(link('/careers/'+c['slug']+'/',E(c['name']),'active' if active==c['slug'] else '') for c in DATA['cities'])+'</nav>'
def layout(slug,title,description,body,kind='Article',toc=True):
 path='/careers/'+slug+'/' if slug else '/careers/'
 schema={'@context':'https://schema.org','@graph':[{'@type':kind,'@id':BASE+path+'#page','url':BASE+path,'name':title,'headline':title,'description':description,'inLanguage':'en','author':{'@type':'Person','@id':BASE+'/#person','name':'Aness Hussein Ali','url':BASE+'/'},'publisher':{'@type':'Person','@id':BASE+'/#person'},'mainEntityOfPage':BASE+path,'image':BASE+'/aness.jpg'}, {'@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':1,'name':'Home','item':BASE+'/'},{'@type':'ListItem','position':2,'name':'Finance careers','item':BASE+'/careers/'}]+([{'@type':'ListItem','position':3,'name':title,'item':BASE+path}] if slug else [])}]}
 if kind=='Article':schema['@graph'][0].update(datePublished='2026-11-27',dateModified='2026-11-27')
 headings=re.findall(r'<section class="article-section" id="([^"]+)"><h2>(.*?)</h2>',body)
 contents='<aside class="article-toc"><p class="kicker">On this page</p><nav aria-label="On this page">'+''.join(link('#'+k,label) for k,label in headings)+'</nav></aside>' if toc else ''
 mobile_contents='<details class="mobile-toc"><summary>On this page</summary><nav aria-label="On this page">'+''.join(link('#'+k,label) for k,label in headings)+'</nav></details>' if toc else ''
 if toc:body=body.replace('</div>', '</div>'+mobile_contents, 1)
 head=f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{E(title)} | Aness Hussein Ali</title><meta name="description" content="{E(description,quote=True)}"><meta name="robots" content="index,follow,max-image-preview:large"><link rel="canonical" href="{BASE+path}"><link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="stylesheet" href="/assets/personal-base.css"><link rel="stylesheet" href="/assets/careers.css"><meta property="og:type" content="{'article' if kind=='Article' else 'website'}"><meta property="og:title" content="{E(title,quote=True)}"><meta property="og:description" content="{E(description,quote=True)}"><meta property="og:url" content="{BASE+path}"><meta property="og:image" content="{BASE}/aness.jpg"><meta property="og:image:alt" content="Aness Hussein Ali"><meta name="twitter:card" content="summary"><meta name="twitter:title" content="{E(title,quote=True)}"><meta name="twitter:description" content="{E(description,quote=True)}"><meta name="twitter:image" content="{BASE}/aness.jpg"><script type="application/ld+json">{json.dumps(schema,ensure_ascii=False)}</script><script src="/assets/careers.js" defer></script></head>'''
 nav='<header><a class="brand" href="/"><span>A</span> Aness Hussein Ali</a><nav aria-label="Main navigation"><a href="/#background">Background</a><a href="/careers/" aria-current="'+('page' if not slug else 'true')+'">Finance careers</a><a href="/careers/firms/">Find firms</a><a href="/careers/finance-salaries/">Salaries</a><a href="/#teaching">Teaching</a></nav></header>'
 bread_label={'firms':'Find firms','employer-careers-links':'Official careers links','us-bank-careers':'50 banks','investment-manager-careers':'20 investment managers','hedge-fund-careers':'50 hedge funds','financial-data-provider-careers':'20 data & services firms'}.get(slug,title)
 bread=f'<nav class="breadcrumbs" aria-label="Breadcrumb"><a href="/">Home</a><span>/</span>'+('<a href="/careers/">Finance careers</a><span>/</span><span>'+E(bread_label)+'</span>' if slug else '<span>Finance careers</span>')+'</nav>'
 foot='<footer><div class="footer-top"><a href="/">Aness Hussein Ali</a><a href="/careers/">Finance careers</a><a href="https://www.linkedin.com/in/anesshusseinali/">Connect on LinkedIn</a></div></footer>'
 author='<div class="author-strip"><img src="/aness.jpg" width="44" height="44" alt=""><div><a href="/#background">Aness Hussein Ali</a><span>Financial engineer · Berkeley Haas MFE</span></div></div>' if kind=='Article' else ''
 page=head+'<body class="careers-site"><a class="skip-link" href="#main">Skip to content</a>'+nav+'<main id="main">'+bread+(('<div class="article-layout">'+contents+'<article>'+body+author+'</article></div>') if toc else body)+'</main>'+foot+'</body></html>'
 target=ROOT/path.strip('/')/'index.html';target.parent.mkdir(parents=True,exist_ok=True);target.write_text(page)
 PAGES[path]={'title':title,'description':description,'kind':kind}
 return page

def firm_card(f):
 cities=' '.join(f['cities']); roles=', '.join(f['roles'])
 regions=' '.join(f.get('regions',[])); collections=' '.join(f.get('collections',[]))
 badges=''.join('<span>'+E(next(c['name'] for c in DATA['cities'] if c['slug']==k))+'</span>' for k in f['cities'])
 if 'us' in f.get('regions',[]):badges+='<span>United States</span>'
 if not badges:badges='<span>Global · check role location</span>'
 if f.get('priority'):badges+='<span class="priority-tag">Priority shortlist</span>'
 evidence_link='' if f['evidence']==f['url'] else '<a href="'+E(f['evidence'],quote=True)+'" target="_blank" rel="noopener noreferrer">'+E(f.get('evidence_label','Location source'))+'</a>'
 return f'''<article class="firm-card" data-city="{cities}" data-region="{regions}" data-collection="{collections}" data-type="{E(f['type'],quote=True)}" data-search="{E((f['name']+' '+roles+' '+f['type']+' '+' '.join(f.get('aliases',[]))).lower(),quote=True)}" data-firm="{E(f['id'])}"><div class="firm-top"><span class="kicker">{E(f['type'])}</span><button class="save-firm" type="button" data-save="{f['id']}" aria-pressed="false" aria-label="Save {E(f['name'],quote=True)}">Save</button></div><h3>{E(f['name'])}</h3><p>{E(f['note'])}</p><p class="firm-roles">{E(roles)}</p><div class="firm-cities">{badges}</div><div class="firm-links"><a href="{E(f['url'],quote=True)}" target="_blank" rel="noopener noreferrer" data-outbound="employer">{E(f.get("careers_label","Official careers"))}</a>{evidence_link}</div></article>'''
def firm_table(city):
 firms=[f for f in DATA['firms'] if city in f['cities']]
 return '<div class="table-wrap" tabindex="0" role="region" aria-label="Employers and careers links"><table><thead><tr><th scope="col">Employer</th><th scope="col">Business</th><th scope="col">Search for</th></tr></thead><tbody>'+''.join(f'<tr><th scope="row"><a href="{E(f["url"],quote=True)}" target="_blank" rel="noopener noreferrer" data-outbound="employer">{E(f["name"])}</a></th><td>{E(f["type"])}</td><td>{E(", ".join(f["roles"]))}</td></tr>' for f in firms)+'</tbody></table></div><p class="small">A starting list, not a vacancy feed. An office does not mean every role is available there. Verify the location on the employer’s own posting.</p>'

def collection_links():
 return '<div class="collection-grid">'+''.join('<a class="collection-card" href="/careers/'+c['slug']+'/"><span class="kicker">Official careers links</span><h3>'+E(c['short_title'])+'</h3><p>'+E(c['description'])+'</p><span class="card-foot">Explore employers</span></a>' for c in DATA.get('employer_collections',[]))+'</div>'
def employer_table(firms,key=None):
 if key:firms=sorted(firms,key=lambda f:(f.get('collection_priority',{}).get(key,2),f.get('collection_order',{}).get(key,999),f['name'].casefold()))
 def rows(items):
  return '<div class="table-wrap" tabindex="0" role="region" aria-label="Official employer careers links"><table class="employer-link-table"><thead><tr><th scope="col">Employer / business</th><th scope="col">Roles to research</th><th scope="col">Apply</th></tr></thead><tbody>'+''.join('<tr><th scope="row">'+E(f.get('collection_names',{}).get(key,f['name']))+'</th><td>'+E(', '.join(f.get('collection_roles',{}).get(key,f['roles'])))+'</td><td><a href="'+E(f['url'],quote=True)+'" target="_blank" rel="noopener noreferrer" data-outbound="employer">'+E(f.get('careers_label','Official careers'))+'</a></td></tr>' for f in items)+'</tbody></table></div>'
 c=next((c for c in DATA.get('employer_collections',[]) if c['key']==key),None)
 if c and c.get('priority_title'):
  first=[f for f in firms if f.get('collection_priority',{}).get(key)==1];rest=[f for f in firms if f not in first]
  return '<div class="employer-tier"><h3>'+E(c['priority_title'])+'</h3><p class="small">'+str(len(first))+' employers to start with</p>'+rows(first)+'</div><div class="employer-tier"><h3>'+E(c['more_title'])+'</h3><p class="small">'+str(len(rest))+' more employers to explore</p>'+rows(rest)+'</div>'
 return rows(firms)

# Hub
city_cards='<div class="city-grid">'+''.join(f'<a class="city-card city-{c["slug"]}" href="/careers/{c["slug"]}/"><span class="kicker">{E(c["region"])}</span><h3>{E(c["name"])}</h3><p>{E(c["teaser"])}</p><span class="card-foot">Explore the city</span></a>' for c in DATA['cities'])+'</div>'
hub='''<section class="career-hero"><div><p class="eyebrow">Finance careers · A practical field guide</p><h1>Find your place<br>in <em>finance.</em></h1><p class="lead">Understand the work. Choose your city. Build an application that shows what you can do.</p><p class="hero-note">Guides to trading, quantitative finance and the roles around them, from Aness Hussein Ali.</p><div class="actions"><a class="button" href="#cities">Choose your city</a><a class="textlink" href="/careers/finance-career-paths/">Compare career paths</a></div></div><aside class="start-card"><p class="kicker">Where are you starting?</p><h2>A clearer next step.</h2><a href="/careers/how-to-get-a-job-in-finance/"><span>I’m exploring finance</span><small>Choose a role and an entry route</small></a><a href="/careers/quant-trader-vs-researcher-vs-developer/"><span>I’m interested in quant</span><small>Compare trading, research and engineering</small></a><a href="/careers/firms/"><span>I’m ready to apply</span><small>Build an employer shortlist</small></a></aside></section>'''
hub+=section('Four cities. Different routes in.','<p class="section-intro">Start with the market you want to work in. Each guide covers employers, application routes, preparation and compensation context.</p>'+city_cards,'cities')
hub+=section('Understand the work before you apply.',cards([DATA['articles'][i] for i in [0,1,2]]),'roles')
hub+='<section class="directory-banner"><div><p class="eyebrow">From research to action</p><h2>Build your list.<br>Make each application count.</h2><p>Filter employers by city and business, save a shortlist on this device and export it for your application tracker.</p></div><a class="button light" href="/careers/firms/">Explore the firm directory</a></section>'
hub+=section('Where to apply',collection_links(),'employer-lists')
hub+=section('Prepare with something to show.',cards(DATA['articles'][3:]),'guides')
hub+=faqs(DATA['hub_faqs'])
hub+='<section class="editorial-note"><img src="/aness.jpg" alt="Aness Hussein Ali" width="72" height="72"><div><h2>A personal perspective. Sources you can check.</h2><p>My background includes Goldman Sachs in New York, Bank of America in London and a Berkeley Haas Master of Financial Engineering. These guides connect career decisions with the work itself. Current employer requirements and published sources take precedence over general guidance.</p><a href="/#background">Explore my background and documents</a></div></section>'
layout('', 'Finance careers in London, New York, Paris & Dubai','Explore finance career paths, trading and quant roles, salaries and firms to apply to in London, New York, Paris and Dubai.',hub,'CollectionPage',False)
# Articles
for a in DATA['articles']:
 body=f'<div class="article-heading"><p class="eyebrow">{E(a["category"])} · {a.get("minutes",6)} min read</p><h1>{E(a["title"])}</h1><p class="lead">{E(a["description"])}</p></div><div class="answer-box"><p class="kicker">The useful starting point</p><p>{E(a["answer"])}</p></div>'
 for s in a['sections']:body+=section(s['title'],s['body'],s.get('id'))
 body+=faqs(a.get('faqs',[]))+sources(a['sources'])
 related=[x for x in DATA['articles'] if x['slug'] in a.get('related',[])]
 body+=section('Keep exploring',cards(related),'related')+citynav()
 layout(a['slug'],a['title'],a['description'],body)
# City pages
for c in DATA['cities']:
 body=f'<div class="article-heading"><p class="eyebrow">City guide · {E(c["region"])}</p><h1>Finance careers<br>in <em>{E(c["name"])}.</em></h1><p class="lead">{E(c["description"])}</p></div>'+citynav(c['slug'])
 body+='<div class="answer-box"><p class="kicker">Start here</p><p>'+E(c['answer'])+'</p></div>'
 for s in c['sections']:body+=section(s['title'],s['body'],s.get('id'))
 body+=section('Firms to put on your research list',firm_table(c['slug'])+f'<a class="textlink" href="/careers/firms/?city={c["slug"]}">Filter and save {E(c["name"])} employers</a>','firms')
 body+=section('How to compare salary offers',c['salary']+'<p><a href="/careers/finance-salaries/">Read the four-city salary guide</a></p>','salaries')
 body+=faqs(c['faqs'])+sources(c['sources'])+section('Build your application',cards([a for a in DATA['articles'] if a['slug'] in ['finance-cv','quant-finance-projects','finance-interview-preparation']]),'prepare')
 layout(c['slug'],f'Finance careers in {c["name"]}: jobs, firms & salaries',c['description'],body)
# Directory, server-rendered cards remain accessible without JS
options='<option value="united-states">United States · all locations</option>'+''.join(f'<option value="{c["slug"]}">{E(c["name"])}</option>' for c in DATA['cities'])
types=''.join(f'<option>{E(t)}</option>' for t in sorted({f['type'] for f in DATA['firms']}))
list_options=''.join('<option value="'+E(c['key'],quote=True)+'">'+E(c['short_title'])+'</option>' for c in DATA['employer_collections'])
body=f'''<section class="directory-heading"><p class="eyebrow">Employer directory</p><h1>Find the firms.<br><em>Build your shortlist.</em></h1><p class="lead">Explore {len(DATA['firms'])} employers, including 50 banks, 50 hedge-fund and systematic-investment employers, 20 investment managers and 20 financial data, index and services firms. Follow official careers pages to check openings and requirements.</p><p class="small">Priority shortlist first · Official recruiting routes</p>'''+collection_links()+f'''</section><section class="directory-tools" aria-label="Filter employers"><div class="filter-row"><label>Search firms or roles<input type="search" id="firm-search" placeholder="Try research, banking, Python…"></label><label>Location<select id="firm-city"><option value="">All locations</option>{options}</select></label><label>Employer list<select id="firm-list"><option value="">All employers</option>{list_options}</select></label><label>Business<select id="firm-type"><option value="">All businesses</option>{types}</select></label></div><div class="filter-actions"><label class="check-label"><input type="checkbox" id="saved-only"> My shortlist <span id="saved-count">(0)</span></label><button type="button" id="export-shortlist" class="text-button">Export shortlist CSV</button><button type="button" id="reset-filters" class="text-button">Reset filters</button><p id="firm-count" role="status" aria-live="polite">{len(DATA['firms'])} employers</p></div><p id="shortlist-status" class="small" role="status">Saved firms stay in this browser. No account needed.</p></section><h2 class="sr-only">Employers</h2><div class="firm-grid" id="firm-results">{''.join(firm_card(f) for f in DATA['firms'])}</div><p id="empty-results" hidden>No firms match these filters. Try another city or reset the filters.</p><noscript><p>All employers are shown below. Filtering and saving need JavaScript. You can also use the city guides.</p></noscript>'''
body+=section('Turn a list into better applications','<div class="three-steps"><div><h3>Choose a team</h3><p>Read the actual role description. An employer name alone tells you little about the work.</p></div><div><h3>Check eligibility</h3><p>Confirm the office, intake, graduation window and work-authorisation requirements.</p></div><div><h3>Record your next action</h3><p>Save the official role URL and deadline in your tracker. Tailor your evidence to that role.</p></div></div><a href="/careers/application-tracker.csv" download>Download a blank application tracker</a>','next')
body+=citynav()+faqs(DATA['directory_faqs'])
layout('firms','Finance & trading firms to apply to: London, New York, Paris & Dubai','Browse 50 banks, 20 investment managers, 50 hedge-fund employers and 20 financial data and services firms. Filter by location and business, save a shortlist and follow official careers links.',body,'CollectionPage',False)
# Curated employer lists, all drawing from the same official-link data.
for collection in DATA.get('employer_collections',[]):
 key=collection['key']; firms=[f for f in DATA['firms'] if key in f.get('collections',[])]
 body='<div class="article-heading"><p class="eyebrow">Where to apply · '+str(len(firms))+' employers</p><h1>'+E(collection['short_title'])+'.<br><em>Find your next team.</em></h1><p class="lead">'+E(collection['intro'])+'</p></div>'
 body+=section('Choose the work', '<div class="three-steps">'+''.join('<div><h3>'+E(t)+'</h3><p>'+E(text)+'</p></div>' for t,text in collection['roles'])+'</div>','roles')
 body+=section('Official careers & application links', '<p>'+E(collection['selection'])+'</p>'+employer_table(firms,key)+'<p><a class="button" href="/careers/firms/?list='+key+'">Filter and save this list</a></p>','apply')
 body+=section('Make the shortlist useful','<ol><li>Choose a role and career level before applying.</li><li>Search the official portal for the exact office, team and eligibility.</li><li>Save the actual role URL and deadline in your tracker.</li><li>Tailor your CV and project examples to that role.</li></ol><p><a href="/careers/application-tracker.csv" download>Download an application tracker</a></p>','plan')
 body+=faqs(collection['faq'])+section('Explore the other lists',collection_links()+'<p><a href="/careers/employer-careers-links/">All official employer careers sources</a></p>','other-lists')
 layout(collection['slug'],collection['title'],collection['description'],body)
body='<div class="article-heading"><p class="eyebrow">Employer sources</p><h1>Official careers links.<br><em>Your application starts here.</em></h1><p class="lead">A single place to find the bank, investment manager, hedge fund and financial data and services careers pages used across these guides.</p></div>'+'<nav class="city-nav" aria-label="Jump to employer links">'+''.join(link('#'+c['key'],E(c['short_title'])) for c in DATA.get('employer_collections',[]))+'</nav>'
for c in DATA.get('employer_collections',[]):
 firms=[f for f in DATA['firms'] if c['key'] in f.get('collections',[])]
 body+=section(c['short_title'],employer_table(firms,c['key'])+'<p><a href="/careers/'+c['slug']+'/">Read the application guide for this list</a></p>',c['key'])
other=[f for f in DATA['firms'] if not f.get('collections')]
body+=section('More banks, trading firms & investment teams',employer_table(other),'more-employers')
body+=section('How to use these sources','<p>Use the official portal to check current openings, the precise location and entry requirements. The city guides cover London, New York, Paris and Dubai; the US filter also includes employers whose roles may be elsewhere in the country.</p><p>Some investment businesses recruit through a parent group. Search the named division in its portal. The lists are curated career resources and are not rankings of fund performance.</p><a class="button" href="/careers/firms/">Search all employers</a>','use')
layout('employer-careers-links','Finance employer careers: banks, funds, data & services','Official application links for 50 banks, 20 investment managers and 50 hedge-fund employers and 20 financial data and services firms, plus trading firms and international employers.',body,'CollectionPage')
(ROOT/'careers/firms-data.json').write_text(json.dumps(DATA['firms'],ensure_ascii=False))
(ROOT/'careers/application-tracker.csv').write_text('Firm,City,Role,Official role URL,Deadline,Eligibility checked,Status,Next action,Notes\n')
# Preserve homepage, adding a single discoverable careers section.
index=ROOT/'index.html';s=index.read_text()
s=re.sub(r'<section id="careers".*?</section>\s*','',s,flags=re.S)
s=s.replace('<a href="/careers/">Finance careers</a>','')
s=s.replace('<a href="#teaching">Teaching</a>','<a href="#teaching">Teaching</a><a href="/careers/">Finance careers</a>')
if '/assets/careers.css' not in s:s=s.replace('</head>','<link rel="stylesheet" href="/assets/careers.css">\n</head>')
feature='<section id="careers" class="section home-careers"><div><p class="eyebrow">Working in finance</p><h2>Find your place<br>in the industry.</h2><p class="bodycopy">Explore the roles, skills and application routes behind a career in finance. Practical guides for London, New York, Paris and Dubai.</p><div class="actions"><a class="button" href="/careers/">Explore finance careers</a><a class="textlink" href="/careers/firms/">Find firms to apply to</a></div></div><div class="home-city-links">'+''.join(link('/careers/'+c['slug']+'/',E(c['name'])) for c in DATA['cities'])+'</div></section>'
s=s.replace('<section class="platform">',feature+'\n<section class="platform">')
if 'skip-link' not in s:s=s.replace('<body>','<body><a class="skip-link" href="#main">Skip to content</a>').replace('<main>','<main id="main">')
index.write_text(s)
# Only generated, canonical HTML pages. Per-page lastmod remains stable on unchanged rebuilds.
state_path=ROOT/'data/build-state.json';old=json.loads(state_path.read_text()) if state_path.exists() else {}
state={};all_paths=['/']+sorted(PAGES)
for path in all_paths:
 file=ROOT/path.strip('/')/'index.html';digest=hashlib.sha256(file.read_bytes()).hexdigest()
 state[path]={'sha256':digest,'lastmod':old.get(path,{}).get('lastmod','2026-11-27') if old.get(path,{}).get('sha256')==digest else '2026-11-27'}
xml='<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'  <url><loc>{BASE+path}</loc><lastmod>{state[path]["lastmod"]}</lastmod></url>\n' for path in all_paths)+'</urlset>\n'
(ROOT/'sitemap.xml').write_text(xml);state_path.write_text(json.dumps(state,indent=2)+'\n')
(ROOT/'robots.txt').write_text('User-agent: *\nAllow: /\nSitemap: '+BASE+'/sitemap.xml\n')
(ROOT/'404.html').write_text('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Page not found | Aness Hussein Ali</title><meta name="robots" content="noindex"><link rel="stylesheet" href="/assets/personal-base.css"><link rel="stylesheet" href="/assets/careers.css"></head><body><main class="error-page"><p class="eyebrow">Page not found</p><h1>Let’s find your<br>next step.</h1><p>This address does not lead to a page on this site.</p><a class="button" href="/careers/">Explore finance careers</a> <a href="/">Go to the homepage</a></main></body></html>')
(ROOT/'data/page-inventory.json').write_text(json.dumps(PAGES,indent=2,ensure_ascii=False)+'\n')
print(f'Built {len(PAGES)} career pages; sitemap contains {len(all_paths)} canonical URLs.')
