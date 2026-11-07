from ipaddress import ip_network
n=ip_network('192.168.1.141/26',False);print(n,n.broadcast_address,len(list(n.hosts())))
def crc(x):
 while x.bit_length()>=3:x^=5<<(x.bit_length()-3)
 return x
assert crc(44)==1 and crc(45)==0
E=[(0,1,8),(0,2,10),(1,2,1),(1,3,5),(1,4,5),(2,3,3),(2,4,2),(3,4,6)]
d=[0,99,99,99,99]
for _ in range(5):
 a=d.copy()
 for u,v,w in E:d[u]=min(d[u],a[v]+w);d[v]=min(d[v],a[u]+w)
 print(d)
