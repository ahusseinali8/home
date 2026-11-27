#!/usr/bin/env python3
"""Verify the generated static pages, internal links, schema and sitemap."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlparse,unquote
import json,xml.etree.ElementTree as ET,subprocess,hashlib
ROOT=Path(__file__).resolve().parents[1]
BASE='https://anesshusseinali.com'
class Page(HTMLParser):
 def __init__(self):
  super().__init__();self.ids=[];self.links=[];self.h1=0;self.titles=0;self.canon=[];self.meta={};self.schemas=[];self.in_schema=False;self.schema='';self.images=[]
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if a.get('id'):self.ids.append(a['id'])
  if tag=='h1':self.h1+=1
  if tag=='title':self.titles+=1
  if tag=='a':self.links.append(a.get('href',''))
  if tag in ('link','script','img'):
   v=a.get('href') if tag=='link' else a.get('src')
   if v:self.links.append(v)
  if tag=='img':self.images.append(a)
  if tag=='link' and a.get('rel')=='canonical':self.canon.append(a['href'])
  if tag=='meta':self.meta[a.get('name') or a.get('property')]=a.get('content')
  if tag=='script' and a.get('type')=='application/ld+json':self.in_schema=True;self.schema=''
 def handle_data(self,s):
  if self.in_schema:self.schema+=s
 def handle_endtag(self,t):
  if t=='script' and self.in_schema:self.schemas.append(json.loads(self.schema));self.in_schema=False
inventory=json.loads((ROOT/'data/page-inventory.json').read_text());paths=['/']+list(inventory)
parsed={}
for path in paths:
 f=ROOT/path.strip('/')/'index.html';p=Page();p.feed(f.read_text());parsed[path]=p
 assert p.h1==1,(path,'H1 count',p.h1)
 assert p.titles==1,(path,'title count')
 assert p.canon==[BASE+path],(path,'canonical',p.canon)
 assert p.meta.get('description') and 'noindex' not in p.meta.get('robots',''),(path,'metadata')
 assert len(set(p.ids))==len(p.ids),(path,'duplicate IDs')
 assert p.schemas,(path,'missing schema')
 for img in p.images:assert 'alt' in img,(path,'missing image alt')
 for href in p.links:
  u=urlparse(href)
  if u.scheme or u.netloc:continue
  from posixpath import normpath
  target_path=normpath(u.path if u.path.startswith('/') else path+u.path) if u.path else path
  target=ROOT/target_path.lstrip('/')
  if target.is_dir():target=target/'index.html'
  assert target.exists(),(path,'broken internal URL',href)
  if u.fragment:
   dest=Page();dest.feed(target.read_text());assert unquote(u.fragment) in dest.ids,(path,'broken fragment',href)
  assert href,(path,'empty URL')
 for schema in p.schemas:
  graph=schema.get('@graph',[schema]);assert all('@type' in x for x in graph)
ns={'s':'http://www.sitemaps.org/schemas/sitemap/0.9'}
xml=ET.fromstring((ROOT/'sitemap.xml').read_text());urls=[u.find('s:loc',ns).text for u in xml]
assert set(urls)=={BASE+x for x in paths},'sitemap mismatch'
assert len(urls)==len(set(urls)),'duplicate sitemap URL'
assert 'Sitemap: '+BASE+'/sitemap.xml' in (ROOT/'robots.txt').read_text()
assert '/404.html' not in urls
for slug in ['london','new-york','paris','dubai']:
 assert (ROOT/'careers'/slug/'index.html').exists()
firms=json.loads((ROOT/'careers/firms-data.json').read_text());assert len({f['id'] for f in firms})==len(firms)
assert all((f['cities'] or f.get('regions') or f.get('location_scope')=='global') and f['url'].startswith(('https://','mailto:')) for f in firms)
assert sum('investment-managers' in f.get('collections',[]) for f in firms)==20
assert sum('hedge-funds' in f.get('collections',[]) for f in firms)==50
assert sum('us-banks' in f.get('collections',[]) for f in firms)==50
assert all(set(f.get('cities',[])) <= {'london','new-york','paris','dubai'} for f in firms)
directory=(ROOT/'careers/firms/index.html').read_text()
assert directory.count('class="firm-card"')==len(firms)
sources_page=(ROOT/'careers/employer-careers-links/index.html').read_text()
for f in firms:assert f['url'] in sources_page,(f['id'],'missing careers source')
assert all('{'+key+'}' not in directory for key in ['options','types','list_options'])
assert 'value="data-services"' in directory
assert 'refinitiv' in directory and 'ftse russell' in directory
for f in firms:assert 'data-firm="'+f['id']+'"' in directory
for key,n in [('investment-managers',20),('hedge-funds',50),('us-banks',50),('data-services',20)]:
 slug=next(c['slug'] for c in json.loads((ROOT/'data/careers.json').read_text())['employer_collections'] if c['key']==key)
 page=(ROOT/'careers'/slug/'index.html').read_text()
 assert page.count('data-outbound="employer"')==n,(slug,'careers link count')
subprocess.run(['node','--check',str(ROOT/'assets/careers.js')],check=True)
before={p:hashlib.sha256((ROOT/p.strip('/')/'index.html').read_bytes()).hexdigest() for p in paths}
subprocess.run(['python3',str(ROOT/'scripts/build-careers.py')],check=True,stdout=subprocess.PIPE)
after={p:hashlib.sha256((ROOT/p.strip('/')/'index.html').read_bytes()).hexdigest() for p in paths}
assert before==after,'non-idempotent generation'
print(f'PASS: {len(paths)} pages, {len(urls)} sitemap entries, internal links/fragments, unique headings/canonicals, JSON-LD, image alt text, directory data, JS syntax and repeatable generation.')
