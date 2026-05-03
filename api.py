import json, socket, base64, hashlib
import requests, urllib3
from flask import Flask, request, jsonify
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad
from datetime import datetime
from google.protobuf.timestamp_pb2 import Timestamp
import MajorLogin_pb2 as mLpB
import MajorLogin_res_pb2 as mLrPb
import GetLoginData_res_pb2 as gLdPb

urllib3.disable_warnings()
app = Flask(__name__)

cK = hashlib.md5(b"\x40\x53\x5f\x30\x5f\x33\x5f\x30").hexdigest()
AeSkEy = b'Yg&tc%DEuh6%Zc^8'
AeSiV  = b'6oyZDr22E3ychjM%'
mLuRl  = "https://loginbp.ggpolarbear.com/MajorLogin"
gLuRl  = "https://clientbp.ggpolarbear.com/GetLoginData"
iNuRl  = "https://100067.connect.garena.com/oauth/token/inspect?token={t}"
mLhDr  = {"User-Agent":"Dalvik/2.1.0 (Linux; U; Android 11; SM-S908E Build/TP1A.220624.014)","Connection":"Keep-Alive","Accept-Encoding":"gzip","Content-Type":"application/octet-stream","Expect":"100-continue","X-GA":"v1 1","X-Unity-Version":"2018.4.11f1","ReleaseVersion":"OB53"}
iNhDr  = {"Accept-Encoding":"gzip, deflate, br","Connection":"close","Content-Type":"application/x-www-form-urlencoded","Host":"100067.connect.garena.com","User-Agent":"GarenaMSDK/4.0.19P4(G011A ;Android 9;en;US;)"}

def enc(d): return AES.new(AeSkEy,AES.MODE_CBC,AeSiV).encrypt(pad(d,16))
def dec(d): return unpad(AES.new(AeSkEy,AES.MODE_CBC,AeSiV).decrypt(d),16)

def jwtPay(s):
    p = s.split('.')[1]
    r = len(p)%4
    return json.loads(base64.urlsafe_b64decode(p+'='*(4-r if r else 0)))

def bUiLd(oId,tok,plat):
    m = mLpB.MajorLogin()
    m.timestamp          = datetime.now().strftime("%Y-%m-%d %H:%M:%S").encode()
    m.game_name          = "free fire"
    m.flag_5             = 4
    m.client_version     = "1.120.1"
    m.os_description     = "Android OS 12 / API-31 (SP1A.210812.016/T505NDXS6CXB1)"
    m.device_form_factor = "Handheld"
    m.carrier            = "we"
    m.connection_type    = "WIFI"
    m.screen_width       = 1334
    m.screen_height      = 800
    m.dpi                = "225"
    m.cpu_info           = "ARM64 FP ASIMD AES | 4032 | 8"
    m.cpu_freq_khz       = 2705
    m.gpu_vendor_model   = "Adreno (TM) 610"
    m.gl_version         = "OpenGL ES 3.2 V@0502.0 (GIT@5eaa426211, I07ee46fc66, 1633700387) (Date:10/08/21)"
    m.account_source_id  = "Google|dbc5b426-9715-454a-9466-6c82e151d407"
    m.ip_address         = "154.183.6.12"
    m.locale             = "ar"
    m.openid             = oId.encode()
    m.platform_type_23   = str(plat).encode()
    m.device_type_24     = "Handheld"
    m.device_model       = "samsung SM-T505N"
    m.access_token       = tok.encode()
    m.flag_30            = 1
    m.carrier_41         = "we"
    m.connection_type_42 = "WIFI"
    m.checksum_57        = b"e89b158e4bcf988ebd09eb83f5378e87"
    m.metric_60          = 22394
    m.metric_61          = 1424
    m.metric_62          = 3349
    m.metric_63          = 24
    m.metric_64          = 1552
    m.metric_65          = 22394
    m.metric_66          = 1552
    m.metric_67          = 22394
    m.flag_73            = 1
    m.app_lib_path       = "/data/app/~~GAY==/com.dts.zbiiiiiiiiiiiiiiiiiiiio==/arm64"
    m.flag_76            = 2
    m.apk_signature_path = "b4d2689433917e66100ba91db790bf37|/data/app/~~GAY==/com.dts.zbiiiiiiiiiiiiiiiiiiiio==/zbi.apk"
    m.flag_78            = 2
    m.flag_79            = 2
    m.unknown_81         = "64"
    m.build_id           = "2019115296"
    m.flag_85            = 1
    m.gl_renderer        = "OpenGLES3"
    m.max_texture_size   = 16383
    m.some_count_88      = 4
    m.city               = "Damanhur"
    m.region_code        = "BH"
    m.timezone_offset    = 31095
    m.platform_str       = "android_max"
    m.big_blob_94        = b"KqsHTzpfADfqKnEg/KMctJLElsm8bN2M4ts0zq+ifY+560USyjMSDL386RFrwRloT0ZSbMxEuM+Y4FSvjghQQZXWWpY="
    m.large_metric_95    = 1
    m.flag_97            = 1
    m.platform_type_99   = str(plat).encode()
    m.platform_type_100  = str(plat).encode()
    m.tzfield_102        = (8<<3|2).to_bytes(1,'little')+b'\x03GAW'
    return enc(m.SerializeToString())

def pKt(aId,ts,jwt,k,iv):
    e  = AES.new(k,AES.MODE_CBC,iv).encrypt(pad(jwt.encode(),16)).hex()
    hx = hex(int(aId))[2:]
    h  = f"0115{'0'*(16-len(hx))}{hx}{hex(ts)[2:].zfill(2)}00000{hex(len(e)//2)[2:]}"
    return h+e

def snd(ip,port,data,t=5.0):
    s = socket.socket(socket.AF_INET,socket.SOCK_STREAM)
    s.settimeout(t)
    try:
        s.connect((ip,port))
        s.sendall(data)
        r=[]
        try:
            while True:
                c=s.recv(4096)
                if not c: break
                r.append(c)
        except: pass
        return b"".join(r)
    finally: s.close()

def vCr(d): return hashlib.md5(d.get("Dev","").encode().replace(b"@",b"\x40")).hexdigest()==cK

def run(tok):
    r = requests.get(iNuRl.format(t=tok),headers=iNhDr,timeout=10).json()
    if 'error' in r: return {"success":False,"error":r.get('error'),"Dev":"ducmz"}
    oId,plat = r['open_id'],r['platform']
    pl = bUiLd(oId,tok,plat)
    x  = requests.post(mLuRl,headers=mLhDr,data=pl,timeout=15,verify=False)
    if not x.ok: return {"success":False,"error":f"MajorLogin {x.status_code}","Dev":"@S_0_3_0"}
    res = mLrPb.MajorLoginRes()
    try:    res.ParseFromString(dec(x.content))
    except: res.ParseFromString(x.content)
    if not res.account_jwt: return {"success":False,"error":"empty jwt","Dev":"@S_0_3_0"}
    cl  = jwtPay(res.account_jwt)
    ts  = Timestamp()
    ts.FromNanoseconds(int(cl.get("exp",0))*1_000_000_000)
    tNs = ts.seconds*1_000_000_000+ts.nanos
    gH  = {"Expect":"100-continue","Authorization":f"Bearer {res.account_jwt}","X-Unity-Version":"2018.4.11f1","X-GA":"v1 1","ReleaseVersion":"OB53","Content-Type":"application/x-www-form-urlencoded","User-Agent":"Dalvik/2.1.0 (Linux; U; Android 9; G011A Build/PI)","Host":"clientbp.ggpolarbear.com","Connection":"close","Accept-Encoding":"gzip, deflate, br"}
    r2  = requests.post(gLuRl,headers=gH,data=pl,timeout=12,verify=False)
    if r2.status_code!=200: return {"success":False,"error":f"GetLoginData {r2.status_code}","Dev":"@S_0_3_0"}
    g = gLdPb.GetLoginDataRes()
    try:    g.ParseFromString(dec(r2.content))
    except: g.ParseFromString(r2.content)
    if not g.ip_port_online: return {"success":False,"error":"ip_port_online empty","Dev":"@S_0_3_0"}
    ip,prt = g.ip_port_online.rsplit(":",1)
    aId = int(cl.get("account_id",res.account_id))
    h   = pKt(aId,tNs,res.account_jwt,res.key,res.iv)
    rsp = snd(ip,int(prt),bytes.fromhex(h))
    return {"success":True,"account_id":aId,"open_id":oId,"platform":plat,"rx":len(rsp),"Dev":"@S_0_3_0"}

@app.get("/ban")
def banEp():
    tok = request.args.get("access","").strip()
    if not tok: return jsonify({"success":False,"error":"missing access token","Dev":"@S_0_3_0"}),400
    out = run(tok)
    if not vCr(out): return jsonify({"error":"ازبي رجع الاسم تع الكريديت","Dev":"@S_0_3_0"}),403
    return jsonify(out)

if __name__=="__main__": app.run(host="0.0.0.0",port=5000,debug=False)
