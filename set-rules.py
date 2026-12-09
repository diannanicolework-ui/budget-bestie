import json,subprocess,urllib.request,urllib.error
P='budget-bestie-844fb'
T=subprocess.check_output(['gcloud','auth','print-access-token']).decode().strip()
rules="""rules_version = '2';
service cloud.firestore {
  match /databases/{database}/documents {
    match /users/{uid}/{document=**} {
      allow read, write: if request.auth != null && request.auth.uid == uid;
    }
  }
}"""
def call(m,u,b):
  r=urllib.request.Request(u,data=json.dumps(b).encode(),method=m,headers={'Authorization':'Bearer '+T,'Content-Type':'application/json','x-goog-user-project':P})
  try: return json.load(urllib.request.urlopen(r))
  except urllib.error.HTTPError as e: print(m,u,e.code,e.read().decode()[:500]); return None
base='https://firebaserules.googleapis.com/v1/projects/'+P
rs=call('POST',base+'/rulesets',{'source':{'files':[{'name':'firestore.rules','content':rules}]}})
if not rs: raise SystemExit('Could not create the rules. Send Claude a screenshot.')
name='projects/'+P+'/releases/cloud.firestore'
out=call('PATCH',base+'/releases/cloud.firestore',{'release':{'name':name,'rulesetName':rs['name']}}) or call('POST',base+'/releases',{'name':name,'rulesetName':rs['name']})
print('DONE! Rules are live :)' if out else 'Something went wrong. Send Claude a screenshot.')
