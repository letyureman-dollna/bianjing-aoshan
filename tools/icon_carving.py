"""灯山彩结。面向城市的舒展姿势为装置推演，手部沿既定的十处出水口收束。"""
from icon_face import Visage
from icon_crown import headdress
from icon_hands import arms,forearm
from icon_robes import *

def sculpt(s,key):
    elbow=V((-s*.97,-.492,1.449))
    with batch('Manjusri' if s<0 else 'Samantabhadra'):
        lotus_seat(s)
        lap(s)
        body(s)
        arms(s,elbow)
        necklace(s)
        with at(T(0,-.049,2.471)@Rz(-s*.211)@Ry(.043*s)@Rx(.143 if s<0 else .164)@S(.962,.962,.982)):
            Visage(s).make()
            headdress(s)
    pivot=webloc(elbow)
    with batch('Palm_'+key,elbow):water=forearm(s,elbow)
    return pivot,water
