import json,math,re,csv,openpyxl,warnings
warnings.filterwarnings('ignore')
OVR={('California','San Francisco'):(37.7793,-122.4193),('Texas','Galveston'):(29.3013,-94.7977),('Nevada','Boulder City'):(35.9786,-114.8325),
     ('Alaska','Anchorage'):(61.2176,-149.8997),('Alaska','Juneau'):(58.3019,-134.4197),('Florida','Orlando'):(28.5384,-81.3789),('Texas','Corpus Christi'):(27.8006,-97.3964),('Arizona','Phoenix'):(33.4484,-112.0740)}
OVR.update({('Florida', 'Jacksonville'): (30.3322, -81.6557), ('Texas', 'Austin'): (30.2672, -97.7431), ('Texas', 'Dallas'): (32.7767, -96.797), ('Texas', 'Houston'): (29.7604, -95.3698), ('Texas', 'San Antonio'): (29.4241, -98.4936), ('Texas', 'Fort Worth'): (32.7555, -97.3308), ('Texas', 'El Paso'): (31.7619, -106.485), ('Texas', 'Lubbock'): (33.5779, -101.8552), ('North Carolina', 'Charlotte'): (35.2271, -80.8431), ('North Carolina', 'Raleigh'): (35.7796, -78.6382), ('North Carolina', 'Greensboro'): (36.0726, -79.792), ('North Carolina', 'Winston-Salem'): (36.0999, -80.2442), ('California', 'Los Angeles'): (34.0522, -118.2437), ('California', 'San Diego'): (32.7157, -117.1611), ('California', 'San Jose'): (37.3382, -121.8863), ('South Carolina', 'Columbia'): (34.0007, -81.0348), ('Arizona', 'Tucson'): (32.2226, -110.9747), ('Arizona', 'Scottsdale'): (33.4942, -111.9261), ('Arizona', 'Mesa'): (33.4152, -111.8315), ('Georgia', 'Atlanta'): (33.749, -84.388), ('Tennessee', 'Nashville'): (36.1627, -86.7816), ('Tennessee', 'Chattanooga'): (35.0456, -85.3097), ('Tennessee', 'Memphis'): (35.1495, -90.049), ('New York', 'New York'): (40.7128, -74.006), ('Alabama', 'Huntsville'): (34.7304, -86.5861), ('Alabama', 'Birmingham'): (33.5186, -86.8104), ('Alabama', 'Mobile'): (30.6954, -88.0399), ('Illinois', 'Chicago'): (41.8781, -87.6298), ('Ohio', 'Columbus'): (39.9612, -82.9988), ('Oklahoma', 'Oklahoma City'): (35.4676, -97.5164), ('Oklahoma', 'Tulsa'): (36.154, -95.9928), ('Oklahoma', 'Norman'): (35.2226, -97.4395), ('Pennsylvania', 'Philadelphia'): (39.9526, -75.1652), ('Arkansas', 'Little Rock'): (34.7465, -92.2896), ('Colorado', 'Denver'): (39.7392, -104.9903), ('Colorado', 'Colorado Springs'): (38.8339, -104.8214), ('Indiana', 'Indianapolis'): (39.7684, -86.1581), ('Kentucky', 'Louisville'): (38.2527, -85.7585), ('Kentucky', 'Lexington'): (38.0406, -84.5037), ('Michigan', 'Detroit'): (42.3314, -83.0458), ('Missouri', 'Kansas City'): (39.0997, -94.5786), ('Nevada', 'Las Vegas'): (36.1699, -115.1398), ('Nevada', 'Henderson'): (36.0395, -114.9817), ('Nevada', 'Carson City'): (39.1638, -119.7674), ('Virginia', 'Virginia Beach'): (36.8529, -75.978), ('Kansas', 'Wichita'): (37.6872, -97.3301), ('Louisiana', 'New Orleans'): (29.9511, -90.0715), ('New Mexico', 'Albuquerque'): (35.0844, -106.6504), ('Oregon', 'Portland'): (45.5152, -122.6784), ('Nebraska', 'Omaha'): (41.2565, -95.9345), ('Georgia', 'Augusta'): (33.4735, -82.0105), ('Georgia', 'Macon'): (32.8407, -83.6324)})
t=json.load(open('towns.json'))
for r in t:
    k=(r['state'],r['town'])
    if k in OVR: r['lat'],r['lon']=OVR[k]; r['coords_note']='Downtown point used (this city covers a large area, so the Census center point is not where most people are)'
def dist(a,b,c,d):
    R=3958.8; p1,p2=math.radians(a),math.radians(c); dp=p2-p1; dl=math.radians(d-b)
    h=math.sin(dp/2)**2+math.cos(p1)*math.cos(p2)*math.sin(dl/2)**2; return 2*R*math.asin(math.sqrt(h))
hubs=json.load(open('major_airports.json')); hos=json.load(open('hospitals_located.json'))
bad=re.compile(r'system office|-online|\bonline\b|administration',re.I)
col=[c for c in json.load(open('colleges_4yr.json')) if not bad.search(c['name'])]
libs=[]
for r in csv.DictReader(open('raw/imls/CSV/pls_fy24_outlet_pud24i.csv',encoding='latin-1')):
    try: libs.append((r['LIBNAME'].title(),float(r['LATITUDE']),float(r['LONGITUD'])))
    except: pass
def nice(s): return re.sub(r"'S\b","'s",s.title())
top=[h for h in hos if h['stars'] and h['stars']>=4]
for r in t:
    la,lo=r['lat'],r['lon']; m=r['must_haves']
    a=min(hubs,key=lambda h:dist(la,lo,h['lat'],h['lon'])); m['nearest_major_airport']=f"{a['name']} ({a['code']})"; m['nearest_major_airport_miles']=round(dist(la,lo,a['lat'],a['lon']))
    h=min(hos,key=lambda h:dist(la,lo,h['lat'],h['lon'])); m['nearest_hospital']=nice(h['name']); m['nearest_hospital_miles']=round(dist(la,lo,h['lat'],h['lon']),1)
    h=min(top,key=lambda h:dist(la,lo,h['lat'],h['lon'])); m['nearest_4_5_star_hospital']=nice(h['name']); m['nearest_4_5_star_hospital_miles']=round(dist(la,lo,h['lat'],h['lon']))
    c=min(col,key=lambda c:dist(la,lo,c['lat'],c['lon'])); m['nearest_4yr_college']=c['name']; m['nearest_4yr_college_miles']=round(dist(la,lo,c['lat'],c['lon']),1)
    m['colleges_within_30mi']=sum(1 for c in col if dist(la,lo,c['lat'],c['lon'])<=30)
    ds=sorted((dist(la,lo,l[1],l[2]),l[0]) for l in libs)
    m['nearest_public_library']=ds[0][1]; m['nearest_public_library_miles']=round(ds[0][0],1); m['public_libraries_within_5mi']=sum(1 for d,_ in ds if d<=5)
json.dump(t,open('towns.json','w'),indent=0)
print(sorted((r['must_haves']['nearest_public_library_miles'],r['town']) for r in t)[-5:])
print([(r['town'],r['must_haves']['colleges_within_30mi'],r['must_haves']['nearest_major_airport_miles']) for r in t if (r['state'],r['town']) in OVR])
