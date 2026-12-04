import re, sys, requests
UA={'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0 Safari/537.36'}
for u in ['https://farosoeste.com.ar/','https://tienda.real-trends.com/farosoeste/','https://tienda.real-trends.com/farosoeste/search?q=3999']:
    try:
        r=requests.get(u,headers=UA,timeout=30)
        imgs=list(dict.fromkeys(re.findall(r'https://[^"\' )]+\.(?:jpg|jpeg|png|webp)',r.text)))
        links=list(dict.fromkeys(re.findall(r'href="([^"]*(?:product|producto|articulo|item)[^"]*)"',r.text)))
        print('TIENDA',u,r.status_code,r.url[:100],len(r.text),'imgs',len(imgs),imgs[:4],'links',links[:6])
    except Exception as e: print('TIENDA',u,'error',e)
