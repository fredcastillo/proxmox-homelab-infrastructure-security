"""Integra dos clientes efímeros propios con PairDrop. Solo intercambia texto de prueba por loopback."""
import argparse
from ipaddress import IPv4Address
import asyncio,json,hashlib,sys
import re
from urllib.parse import urlencode, urlsplit, parse_qs
from unittest.mock import patch
from aiortc import RTCPeerConnection, RTCConfiguration, RTCSessionDescription
from websockets.asyncio.client import connect
from websockets.exceptions import ConnectionClosed
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument("servidor",type=IPv4Address,help="IPv4 privada de tu servidor PairDrop")
modes=parser.add_mutually_exclusive_group()
modes.add_argument("--sala",action="store_true",help="Crear una sala temporal de cinco letras y usarla solo para esta prueba")
modes.add_argument("--inactividad",action="store_true",help="Comprobar si caduca una sala de prueba cuyo único participante deja de responder")
args=parser.parse_args()
if not args.servidor.is_private or args.servidor.is_unspecified or args.servidor.is_reserved:
    parser.error("Usa el servidor local del laboratorio")
if not __debug__:
    raise SystemExit("Activa las comprobaciones de Python, sin -O")
origin=f'http://{args.servidor}:3000'
url=origin.replace('http:', 'ws:')+'/server?webrtc_supported=true'
payload=(b'Prueba de integridad en la red local. '*30)[:892]

async def receive(ws,*kinds):
    while True:
        m=json.loads(await ws.recv())
        if m.get("type")=="ping":await ws.send('{"type":"pong"}')
        if m.get("type") in kinds:return m

async def check_idle(conn):
    async with conn() as first:
        await receive(first,'display-name')
        await first.send('{"type":"create-public-room"}')
        room=(await receive(first,"public-room-created"))["roomId"]
        assert re.fullmatch("[a-z]{5}",room)
        start=asyncio.get_running_loop().time()
        unanswered=0
        try:
            async with asyncio.timeout(12):
                while True:
                    message=json.loads(await first.recv())
                    if message.get('type')=='ping':
                        unanswered+=1
        except ConnectionClosed:
            elapsed=asyncio.get_running_loop().time()-start
            print(f"Se cerró el único cliente tras {elapsed:.1f} s. Latidos sin responder: {unanswered}.")
        except TimeoutError:
            raise RuntimeError("El servidor no cerró la sesión en 12 s. Revisa la versión y los tiempos de espera.")
        assert unanswered>0
        async with conn() as second:
            await receive(second,'display-name')
            await second.send(json.dumps({"type":"join-public-room","publicRoomId":room,"createIfInvalid":False}))
            result=await receive(second,'public-room-id-invalid','peers')
            assert result['type']=='public-room-id-invalid'
            print("El servidor rechazó el código de la sala de prueba vacía. No se creó otra sala.")

async def run():
    def conn(): return connect(url,origin=origin,proxy=None,open_timeout=8,close_timeout=3)
    if args.inactividad:
        return await check_idle(conn)
    async with conn() as ws1,conn() as ws2:
        a=(await receive(ws1,'display-name'))['peerId']
        b=(await receive(ws2,'display-name'))['peerId']
        assert a and b and a!=b
        if args.sala:
            await ws1.send('{"type":"create-public-room"}')
            room=(await receive(ws1,"public-room-created"))["roomId"]
            assert re.fullmatch("[a-z]{5}",room)
            qr_url=origin+"/?"+urlencode({"room_id":room})
            normalized=parse_qs(urlsplit(qr_url).query)["room_id"][0].upper().lower()
            assert normalized==room
            await ws2.send(json.dumps({"type":"join-public-room","publicRoomId":normalized,"createIfInvalid":False}))
            m=await receive(ws2,"peers")
            assert m["roomType"]=="public-id" and m["roomId"]==room
            print("Sala temporal activa. Segundo cliente admitido con las cinco letras.",flush=True)
        else:
            for w in [ws1,ws2]:
                await w.send('{"type":"join-ip-room"}')
                m=await receive(w,'peers')
                assert m['roomType']=='ip'
        assert any(peer['id']==a for peer in m['peers'])
        assert (await receive(ws1,'peer-joined'))['peer']['id']==b
        print('PairDrop. Dos clientes distintos se reconocieron en la misma sala.',flush=True)
        x,y=[RTCPeerConnection(RTCConfiguration(iceServers=[])) for i in range(2)]
        try:
            chan=x.createDataChannel("data-channel",ordered=True)
            opened=asyncio.Event()
            chan.on('open',opened.set)
            remote=asyncio.Queue()
            client=asyncio.Queue()
            chan.on('message',client.put_nowait)
            @y.on('datachannel')
            def accept(ch):
                remote.put_nowait(ch)
                ch.on('message',remote.put_nowait)
            async def signal(w,w2,con,src,dst):
                packet={'type':'signal','roomType':m['roomType'],'roomId':m['roomId'],'to':dst,'sdp':{'sdp':con.localDescription.sdp,'type':con.localDescription.type}}
                await w.send(json.dumps(packet))
                answer=await receive(w2,'signal')
                assert answer['sender']['id']==src
                return RTCSessionDescription(**answer['sdp'])
            with patch('aioice.ice.get_host_addresses',return_value=['127.0.0.1']):
                await x.setLocalDescription(await x.createOffer())
                await y.setRemoteDescription(await signal(ws1,ws2,x,a,b))
                await y.setLocalDescription(await y.createAnswer())
                await x.setRemoteDescription(await signal(ws2,ws1,y,b,a))
            await opened.wait()
            peer=await remote.get()
            print('WebRTC. Canal local establecido sin TURN ni STUN.',flush=True)
            desc={'name':'Ensayo.txt','size':len(payload),'mime':'text/plain'}
            chan.send(json.dumps(dict(type='request',header=[desc],totalSize=len(payload),imagesOnly=False,thumbnailDataUrl="")))
            assert json.loads(await remote.get())['header']==[desc]
            peer.send(json.dumps({'type':'files-transfer-response','accepted':True}))
            assert json.loads(await client.get())['accepted']
            chan.send(json.dumps(dict(type='header',**desc)))
            chan.send(payload)
            assert json.loads(await remote.get())['size']==len(payload)
            copied=await remote.get()
            assert hashlib.sha256(copied).digest()==hashlib.sha256(payload).digest() and copied==payload
            peer.send('{"type":"file-transfer-complete"}')
            assert json.loads(await client.get())['type']=='file-transfer-complete'
            print('Bytes enviados y recibidos',len(copied),'SHA-256 coincide, confirmación recibida.')
        finally:
            await asyncio.gather(x.close(),y.close())
asyncio.run(asyncio.wait_for(run(),timeout=35),loop_factory=asyncio.SelectorEventLoop)
if not args.inactividad:
    print('SHA-256', hashlib.sha256(payload).hexdigest())
print('Cierre de ambos clientes correcto')
