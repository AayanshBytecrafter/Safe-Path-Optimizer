import urllib.request
import json

query = '''
[out:json][timeout:15];
area[name="Dehradun"]->.searchArea;
(
  node["amenity"~"university|college"](area.searchArea);
  node["tourism"~"attraction|museum"](area.searchArea);
  node["historic"](area.searchArea);
);
out 20;
'''
url = 'http://overpass-api.de/api/interpreter'
data = query.encode('utf-8')
req = urllib.request.Request(url, data=data, headers={'User-Agent': 'SafePathOptimizer/1.0'})
try:
    with urllib.request.urlopen(req) as response:
        print(response.read().decode('utf-8'))
except Exception as e:
    print('Error:', e)
