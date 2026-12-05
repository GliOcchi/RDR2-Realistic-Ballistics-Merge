from individual import *
for f in donors:
 a=records(parse(rb/f));b=records(X.fromstring(files[prefix+f]))
 def layout(n):
  return {hash_id(p.findtext('AttachBone')): [(hash_id(x.findtext('Name')),x.find('Default').get('value').lower()) for x in p.find('Components')] for p in n.find('AttachPoints')}
 for name,w in a.items():
  x,y=layout(w),layout(b[name]);print(name,'attach change',x!=y,'touched',[n.tag for n in w if sig(n)!=sig(b[name].find(n.tag))])
