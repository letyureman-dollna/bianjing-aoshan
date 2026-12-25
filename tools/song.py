"""东京灯山。北面朝向御街，叠山木骨、双龙与水戏分别编组。"""
from icons import *
import song_joinery as joinery
import hoist_joinery as winch
from eaves import burning,cup
from aerial import effigy as flying_figure
def peak(x,y,b,h,r,seed,material='rock'):
    # 仿青绿皴染的曲面彩峰。横截面起伏不规则，峰背露出木胎。
    ra=random.Random(seed)
    bands=[ra.uniform(.74,1.16) for _ in range(30)]
    nx=30;ny=30
    p=ra.uniform(.2,.85);q=ra.uniform(-.17,.15)
    def sample(i,j):
        a=i*tau/nx;t=j/ny;u=t**1.45
        radius=r*max(.001,.96-.4*t-.16*t*t-.4*t**7)*(1+.099*sin(t*19+p*8))
        wid=radius*bands[i%nx]*(1+.074*sin(a*7+t*21)+.043*sin(a*11+t*37))
        z=b+h*(t+(sin(a*3+.8)+.42*cos(a*7+2*t))*.043*sin(pi*t))
        px=x+wid*cos(a)+q*r*t*2+r*.081*sin(t*7+p)
        py=y+.77*wid*sin(a)+t*r*.156
        # 中峰的背面收在贮水柜前。空出槽口、柜底与两侧的操作位置。
        if py>8.46:
            strength=clamp((z-16.3)/2.7)*clamp((8.29-abs(px))/2.95)
            py=mix(py,8.46+.241*math.tanh((py-8.46)/.241),strength)
        # 彩山在两座攒尖亭的台基下收坡，后脊仍从亭后露出。
        if z>17.26 and abs(x)>4.:
            basin=clamp((7.03-abs(abs(px)-10.484))/2.334)*clamp((6.77-abs(py-4.496))/2.176)
            z=mix(z,17.26+.673*math.tanh((z-17.26)/.673),basin)
        elif abs(x)<.01 and z>23.41:
            z=23.41+.919*math.tanh((z-23.41)/.919)
        return V((px,py,z))
    grid([[sample(i,j) for i in range(nx+1)] for j in range(ny+1)],material,uvbox(0,0,2,2))
    for i in [16,19,21,25,28]:
        ps=[sample(i,j)-V((0,.08,0)) for j in range(4,ny)]
        tube(ps,.033,'oldgold',4)
        for j in range(0,len(ps)-1,1):
            k=ps[j]
            if ra.random()<.73:point(k+V((0,-.022,.025)),ra.uniform(.061,.096),0)
    for j in (7,13,18,22,26):
        ps=[sample(i,j)+V((0,-.124,.15*sin(i*.56))) for i in range(15,31)]
        for i in range(45):
            k=14.98*i/44;v=ps[int(k)].lerp(ps[int(k)+1],k%1)
            point(v,ra.uniform(.047,.11),1 if i%5 else 0)
        for i in (2,5,8,11,14):
            v=ps[i];r=ra.uniform(.211,.393);shape=choice([0,1,2])
            c=(v.x,v.y-r-.107,v.z)
            hinge=(c[0],c[1],c[2]+1.782*r)
            rod((v.x,v.y+.11,hinge[2]),hinge,.021,'oldgold',6)
            fitting.join(c,r,shape,hinge)
            lamp(c,r,shape,choice([0,1,2]))
from dragon_clouds import cloud,silk_disk,border_flame
def construct_gate(x,w,height,index):
    # 门顶覆瓦，贯通门道保持与棚后相连
    k=index==1
    with at(T(x,-4.42,.02)):
        for side in (-1,1):
            for y in (-1.6,1.72):
                pillar(w*.503*side,y,0,height,.464 if k else .344,False)
            x0=w*.521*side
            for z in (1.3,height-1.4):
                r=.462 if k else .358
                lamp((x0,-2.26,z),r,1,0)
                hinge=V((x0,-2.26,z+1.88*r))
                fitting.join((x0,-2.26,z),r,1,hinge,detail=True)
                rod(hinge,(x0,-1.636,hinge.z),r*.074,'chased',9)
            for i in range(14):
                pos=(x0-side*.24,-2.166 if k else -2.061,.82+i*(height-1.777)/13)
                cup(pos,1.14);burning(pos,.084,0)
        # 正、背两排分置铺作，承檐枋架在上层栱背。门额两端的角铺作让出明间匾额。
        from eave_fittings import carved_block
        box((0,0,height-.342),(w+1.133,4.142,.422),'carmine',uvbox(0,0,w*.32,.16))
        box((0,0,height+.527),(w+1.356,4.542,.164),'teal',uvbox(0,0,w*.26,.137))
        for z0,m,d,w1,reach in [(-.604,'oldgold',.097,1.235,4.22),(-.176,'oldgold',.063,1.197,4.224),(.453,'oldgold',.042,1.412,4.614),(.617,'chased',.037,1.43,4.613)]:
            carved_block((0,0,height+z0),(w+w1,reach,d),m,.012)
        joinery.underside(w,height,k)
        for faceSign in [-1,1]:
            with at(T(0,0,height)@Rz(pi if faceSign==1 else 0)):
                for z0,m,w1 in [(-.526,'chased',.023),(-.462,'jade',.024),(-.257,'chased',.014)]:
                    rod((-w*.5-.541,-2.08,z0),(w*.5+.541,-2.08,z0),w1,m,8)
                for j in range(-3,4):
                    x=w*j/6
                    size=.947 if abs(j)==3 else .821
                    bracket(x,-1.988,.182,.21,size)
                    # 栌斗卧于阑额，前挑的拱眼下留出暗面。
                    carved_block((x,-1.986,-.275),(.496,.501,.116),'teal',.016)
                    carved_block((x,-1.991,-.246),(.502,.512,.026),'oldgold',.007)
                    for sg in [-1,1]:
                        rod((x+sg*.141,-2.237,-.302),(x+sg*.141,-2.264,-.302),.026,'chased',10)
                carved_block((0,-2.489,.487),(w+1.697,.312,.097),'carmine',.016)
                for d in [-.029,.029]:
                    rod((-.5*w-.835,-2.647,.487+d),(.5*w+.835,-2.647,.487+d),.009,'gold',8)
        for side in (-1,1):
            bracket(side*(w*.5+.09),0,height+.183,.21,.935)
        for z,m in [(height-.554,'oldgold'),(height+.538,'gold')]:
            box((0,-2.278,z),(w+1.461,.102,.047),m)
        sign((0,-2.53,height-.481),w*.704,1.41 if k else .98,index)
        roof(0,0,height+.92,w+3.66,6.26,2.16 if k else 1.49,2 if k else 1,.39)
        for side in (-1,1):
            for k2 in range(3):
                fx=side*(w*.405-.115*k2)
                ball((fx,-2.42,height-.231-.192*k2),.137,'gilt',8,5)
            swag((side*w*.473,-2.051,height-1.28),(side*.082,-2.053,height-1.114),.302,.264,'silk')
        for j in range(7):
            lamp(((j-3)*w/8,.27,height-1.14),.268,j%2,1)
            fitting.join(((j-3)*w/8,.27,height-1.14),.268,j%2,((j-3)*w/8,.27,height-.493))
        light((0,-3.21,height-1.97),0,521 if k else 275,1.81)
        light((0,1.22,height-2.33),0,382,1.8,False)
def front():
    core.new_collection('10 | 三门彩棚')
    with batch('Gates'):
        construct_gate(0,8.17,7.13,1)
        for side in (-1,1):
            construct_gate(side*15.82,5.78,5.64,2 if side<0 else 3)
            for a,b in [(4.21,12.74),(18.87,25.04)]:
                w=b-a;x=side*(a+b)/2
                box((x,.32,3.657),(w,10.1,7.3),'teal',uvbox(0,0,2,2))
                box((x,-4.81,.557),(w,.71,1.114),'stone')
                for k in range(4):
                    xx=(a+.47+k*(w-.94)/3)*side
                    x2=xx+side*w*.129
                    box((xx,-4.922,4.11),(.155,.309,6.16),'gold')
                    for j in range(3):
                        if k<3:
                            w2=(w-.92)/3;h2=1.93
                            px=xx+side*w2*.5;z=2.2+j*2.021
                            face([(px-w2*.477,-4.986,z-h2*.489),(px+w2*.477,-4.986,z-h2*.489),(px+w2*.477,-4.986,z+h2*.489),(px-w2*.477,-4.986,z+h2*.489)],'fresco',medallion((k+j)%2))
                            joinery.framed_panel(px,-4.988,z,w2*.954,h2*.978)
                            r=.519 if j%2 else .457
                            mount=1.733*r+.028
                            back=-5.693 if j%2 else -5.565
                            lamp((px,back,z),r,(j+k)%3,(k+j)%2)
                            hinge=(px,back,z+mount)
                            fitting.join((px,back,z),r,(j+k)%3,hinge,detail=True)
                            rod(hinge,(px,-4.864,z+mount),.028,'oldgold',12)
                            ring(hinge,.053,.012,'chased','yz',18,6)
                            ball((px,back-.027,z+mount),.039,'chased',12,7)
                    for j in range(16):
                        pos=(xx,-5.236,1.3+j*.379)
                        cup(pos);burning(pos,.074,0)
                for j in range(4):
                    box((x,-5.02,1.154+j*2.011),(w,.263,.123),'vermilion')
                box((x,-1.35,7.217),(w,8.3,.227),'oldgold')
                rail((a*side,-5.49,7.325),(b*side,-5.49,7.325),.92,1.237)
                light((x,-6.351,4.6),0,339,2.1)
    with batch('InnerRoofs'):
        for s in (-1,1):
            rod((s*15.85,1.735,5.462),(s*15.85,11.09,5.462),.035,'oldgold',7)
            rod((s*2.93,1.735,5.986),(s*2.93,11.09,5.986),.035,'oldgold',7)
            for j in range(7):
                fitting.join((s*15.85,3+j*1.32,4.526),.433,0,(s*15.85,3+j*1.32,5.462))
                fitting.join((s*2.93,2+j*1.396,5.31),.334,1,(s*2.93,2+j*1.396,5.986))
                lamp((s*15.85,3+j*1.32,4.526),.433,0,j%2)
                lamp((s*2.93,2+j*1.396,5.31),.334,1,j%2)
        for x in (-24.96,24.96):
            pavilion(x,1.7,.38,4.35,5.21,3.68,2,1,.22)
        for x in (-17.53,17.53):
            joinery.corner_bay(x)
            pavilion(x,5.4,8.13,6.817,5.329,3.738,1,1,.43)
            for k in range(4):
                lamp((x+(k-1.5)*1.429,1.53,10.741),.41,1,k%2)
                fitting.join((x+(k-1.5)*1.429,1.53,10.741),.41,1,(x+(k-1.5)*1.429,1.53,12.246),detail=True)
    with batch('GateDepth'):
        for x,w,h in [(0,7.68,5.62),(-15.84,5.77,4.28),(15.84,5.77,4.28)]:
            for k in range(5):
                y=-2.08+2.987*k
                for a in [-1,1]:
                    u=x+a*w*.491
                    pillar(u,y,.03,h+.454,.153,False)
                    lamp((u-a*.286,y-.29,h-.721),.352,1,(k+1)%3)
                    pivot=(u-a*.286,y-.29,h+.071)
                    fitting.join((u-a*.286,y-.29,h-.721),.352,1,pivot,detail=True)
                    rod(pivot,(pivot[0],y,h+.185),.022,'darkBrass',12)
                    ring(pivot,.036,.009,'chased','yz',20,7)
                joinery.lintel_at(x,y,h+.375,w+.26,.413,.537)
                box((x,y,h+.145),(w+.293,.437,.079),'gold')
                swag((x-.481*w,y-.28,h),(x+.481*w,y-.28,h),.371,.252,'silk',6)
            for a in (-1,1):
                z=.91
                rail((x+a*w*.472,-2.29,.024),(x+a*w*.472,10.39,.024),z,1.421)
                box((x+a*w*.503,4.831,h*.488),(.23,13.984,h),'lacquer')
                for j in range(4):
                    p=x+a*w*.479
                    with at(T(p,-.51+j*3,1.14)@Rz(-a*pi/2)):
                        screen(0,0,0,2.77,h-1.52,4,detail=True)
            light((x,4.73,h*.716),0,407,2.58)
            light((x,8.647,1.98),1,294,1.721)
        # 挡水木屏藏在门道尽端，两边仍能通行。
        box((0,11.119,2.713),(5.54,.339,5.473),'teal')
        for faceSide in (-1,1):
            with at(T(0,11.119+.167*faceSide,2.737)@Rz(pi if faceSide>0 else 0)):
                joinery.framed_panel(0,-.012,0,5.334,5.192)
                for d in [-1,1]:
                    joinery.block((0,-.052,d*2.494),(5.231,.088,.106),'oldgold',.012)
                    for k in [-1,1]:
                        joinery.rosette((d*2.053,-.052,k*2.019),.198,'coral','chased',8,2)
                if faceSide==1:
                    joinery.block((0,-.013,0),(4.998,.094,4.772),'lacquer',.029)
                    for j in range(-6,7):
                        joinery.block((j*.375,-.081,0),(.346,.067,4.612),'beam' if j%2 else 'cedarCut',.013)
                    for z in (-2.046,0,2.046):
                        joinery.block((0,-.136,z),(5.047,.104,.179),'carmine',.014)
                        for j in range(-6,7):
                            ball((j*.375,-.184,z),.029,'chased',10,6)
        for i in (-1,1):
            pillar(i*2.682,10.89,0,5.524,.163)
            lamp((i*2.373,10.495,3.738),.37,1,1)
            lamp((i*2.373,10.495,2.499),.343,0,0)
            for z,r,k in [(3.738,.37,1),(2.499,.343,0)]:
                hinge=(i*2.373,10.495,z+1.76*r)
                fitting.join((i*2.373,10.495,z),r,k,hinge)
                rod(hinge,(i*2.373,11.07,hinge[2]),.027,'oldgold',7)
            for j in range(3):
                join_crowd(i*(1.436+.311*j),1.72+j*1.834,0,.925,j+.24*i,j+3,True)
        relief(0,10.924,2.844,1.97,1)
        light((0,8.921,3.459),1,477,1.9)
        for j in range(10):
            xx=.546*(j-4.5)
            lamp((xx,10.538,5.21),.222,j%2,j%3)
            fitting.join((xx,10.538,5.21),.222,j%2,(xx,10.538,5.664))
            rod((xx,10.538,5.664),(xx,10.972,5.4),.022,'oldgold',6)
    with batch('CentralTribune'):
        box((0,.547,9.708),(12.281,7.421,.561),'carmine')
        box((0,.494,9.978),(12.554,7.551,.183),'gold')
        for i in range(-5,6):
            pillar(i*1.09,-2.541,10.05,3.427,.114,False)
            if i%2:bracket(i*1.09,-2.626,13.37,.157)
        screen(0,-2.04,10.071,10.97,3.41,15)
        sign((0,-3.091,11.702),9.023,1.627,0)
        for x in (-5.42,5.42):
            fitting.join((x,-3.38,11.83),.586,1,(x,-3.38,13.651),detail=True)
            lamp((x,-3.38,11.83),.586,1,0)
        rail((-6.16,-3.371,10.05),(6.16,-3.371,10.05),.78,1.11)
        roof(0,.411,13.66,15.47,9.69,2.766,2,.32)
        light((0,-5,12.27),1,606,2.76)
def landscape():
    core.new_collection('11 | 青绿彩山')
    with batch('Peaks'):
        for i,(x,y,z,h,r) in enumerate([(0,6.77,6.76,23.85,8.717),(-8.9,4.73,5.67,18.67,6.39),(9.68,4.09,6.08,17.98,6.202),(-15.84,7.55,6.597,10.47,7.182),(17.09,6.72,6.64,12.05,6.57),(-22.73,3.087,6.401,9.523,5.64),(23.103,3.28,6.411,10.922,5.61),(-5.4,6.711,12.043,17.6,4.49),(5.23,5.608,12.04,16.385,4.558)]):
            peak(x,y,z,h,r,154+i,['deep','rock','cliff'][i%3])
        for s in (-1,1):
            for x,z,r in [(3.88,16.34,1.21),(7.589,21.562,.94),(16.4,14.85,1.417),(20.711,9.54,1.31),(26,7.924,.87),(3.7,23.78,.977)]:
                cloud(s*x,-3.138,z,r,s<0)
    with batch('ImmortalSilk'):
        silk_disk()
        for t in range(36):
            a=tau*t/36
            with at(T(0,-1.416,19.843)@Ry(a)):
                border_flame(t)
                point((0,-.29,4.233),.137,1)
                if t%3==0:
                    c=(0,-.19,4.879)
                    lamp(c,.344,2,t%2)
                    # 辐条在圆画背面，灯随圆周的局部坐标转动。
                    rod((0,.067,3.893),(0,.067,5.491),.05,'oldgold',16,.031)
                    rod((0,.086,5.463),(0,-.216,5.463),.036,'brassShadow',12)
                    fitting.join(c,.344,2,(0,-.19,5.463),detail=True)
                    ball((0,-.219,5.463),.041,'chased',12,7)
        light((0,-4.625,20.4),1,921,3)
    with batch('JadePavilion'):
        for s in (-1,1):
            with at(T(s*10.484,4.496,0)):
                box((0,0,17.87),(6.52,5.45,.556),'carmine')
                box((0,0,18.06),(6.642,5.557,.092),'oldgold')
                for side in [-1,1]:
                    beam((side*1.391,1.17,15.675),(side*2.78,-2.182,17.801),.24,.26,'teal')
            pavilion(s*10.484,4.496,18.156,5.91,4.785,3.221,1,1,0)
            swag((s*3.542,.14,26.16),(s*12.85,.001,21.458),1.54,.42,'silk',7)
            swag((s*4.68,-1,24.847),(s*14.158,-.71,20.128),1.475,.31,'turquoise',10)
            hanging((s*.237,1.981,32.43),(s*18.219,2.11,15.33),2.426,15,.306,-1,-1)
            hanging((s*10.232,2.224,22.426),(s*24.695,-1.297,10.492),1.38,13,.304,-1,-1)
            light((s*10.4,-1.28,22.717),0,542,3.31)
        box((0,4.701,24.51),(12.94,8.96,.568),'teal')
        box((0,4.701,24.84),(13.061,9.296,.243),'oldgold')
        rail((-6.481,-.146,24.914),(6.481,-.146,24.914),.89,1.215)
        pavilion(0,4.07,24.915,9.42,6.068,3.686,2,2,.271)
        for j in range(-5,6):
            lamp((j*.969,.112,27.36),.366,j%2,1 if j%2 else 0)
            fitting.join((j*.969,.112,27.36),.366,j%2,(j*.969,.112,28.844),detail=True)
        light((0,-1.92,28.117),0,1130,3.78)
    with batch('VotiveLantern'):
        with at(T(0,4.176,35.485)):
            joinery.crown_light()
            lamp((0,0,1.744),.804,2,1,seat=True)
            point((0,-.211,1.771),.456,1)
            light((0,-1.14,1.64),1,473,2)
def build():
    front()
    landscape()
    for s in (-1,1):
        core.new_collection('20 | 文殊青狮' if s==-1 else '21 | 普贤白象')
        assembly(s)
        core.new_collection('22 | 西龙' if s==-1 else '23 | 东龙')
        dragon(s)
    apparatus()
    acrobats()


def apparatus():
    core.new_collection('30 | 辘轳与贮水木柜')
    # 以桶侧短轴为定轴翻转。拨叉、支座、木槽与侧耳均为当代运动学推演。
    trunnion=(0,15.334,23.477)
    driver=(0,-.246,.205)
    handle_start=1.267
    axle=(0,14.76,25.263)
    with batch('Skeleton'):
        for x in range(-24,25,4):
            h=7.85+16.4*(1-abs(x/26)**1.45)
            # 横档托于柜底下，柱头和斜撑均避开柜内与引水槽。
            if x==0:h=20.272
            y=9.15 if abs(x)<10 else 8.52
            low=8 if x in [-16,0,16] else 0
            for yy in [y,y+3.29]:
                rod((x,yy,.05+low),(x,yy,h),.163,'cedar',24,.131)
                for j in range(low,int(h),4):
                    rod((x,yy,j+.17),(x,yy,j+.42),.202,'oldgold',18)
            for z in range(low,int(h)-2,4):
                beam((x,y,z+.22),(x,y+3.3,z+3.67),.134,.18,'bamboo')
                if x<24 and (z>=8 or x+4 not in [-16,0,16]) and not (z>=20 and x in [-4,0]):
                    beam((x,y+3.31,z+.24),(x+4,y+3.31,z+.24),.241,.26,'cedar')
                    beam((x,y+3.32,z+.43),(x+4,y+3.32,z+3.91),.133,.22,'bamboo')
        for xo in [-16,0,16]:
            for yy in [9.08,12.39]:
                box((xo,yy,8.032),(8.31,.72,.686),'cedar')
                for a in (-1,1):beam((xo+a*4,yy,5.76),(xo+a*1.457,yy,7.894),.342,.45,'vermilion')
        for s in (-1,1):
            x=s*3.15
            rod((x,14.67,.1),(x,14.67,24.21),.182,'cedar',32)
            beam((x,14.67,21.517),(x,12.2,17.43),.235,.295,'cedar')
            beam((x,14.67,20.81),(x,14.67,25.67),.179,.316,'vermilion')
            winch.scaffold(s)
            hanging((x,14.614,19.931),(s*17.73,11.764,14.4),1.71,12,.368,-1)
        box((0,12.057,20.452),(7.58,5.265,.337),'cedar')
        box((0,11.1,20.768),(5.96,3.75,.266),'oldgold')
        winch.tank()
        for s in (-1,1):
            # 入肩处收口，管线藏于衣袖之内，最后一节接到肘轴。
            dz=.176 if s>0 else 0
            pipe=[(s*2.771,11.418,21.175),(s*4.316,11.461,20.676),(s*6.257,10.802,16.641),(s*8.46,7,10.268),(s*8.46,-6.43,6.35),(s*8.46,-9.376,6.344+dz),(s*8.204,-9.67,6.412+dz),(s*7.879,-9.789,6.367+dz),(s*7.66,-9.917,6.308+dz),(s*7.49,-10.162,6.215+dz)]
            core.info.setdefault('pipes',[]).append([webloc(p) for p in pipe])
            tube(curve(pipe,6),lambda t:.19-.109*clamp((t-.409)/.153),'copper',12)
            for i,p in enumerate(pipe):ball(p,.244 if i<5 else .094,'gold',10,6)
            beam((s*.86,13.692,20.68),(s*.86,14.79,25.406),.378,.367,'cedar')
            beam((s*.86,13.265,20.675),(s*.86,14.72,25.25),.297,.321,'vermilion')
            rod((s*.96,14.76,axle[2]),(s*1.16,14.76,axle[2]),.391,'darkBrass',64)
            winch.washer((s*1.144,14.76,axle[2]),.392,.05,'oldgold',60)
            for j in range(12):
                a=tau*j/12
                winch.cap_x(1.164*s,14.76+.309*cos(a),axle[2]+.309*sin(a),.028,.017,s,18)
        # 背面供人操作的踏板、销孔、护栏和辘轳支架
        for side in [-1,1]:
            winch.platform(side)
            for yy in [12.972,15.37]:
                beam((side*1.283,yy,22.274),(side*3.11,14.617,20.201),.188,.191,'cedar')
            rail((side*4.092,12.761,22.589),(side*4.092,15.581,22.589),1.04,1.38)
            rail((side*4.092,12.761,22.589),(side*1.45,12.761,22.589),1.04,1.38)
            for j in range(5):
                for yy in [9.146,13.059]:
                    box((side*(.237+.561*j),yy,22.194),(.31,.121,.061),'gold')
        winch.flume()
        for side in (-1,1):
            x=side*3.26
            light((x-side*.546,10.524,23.138),1,264,1.17)
            box((side*1.918,12.103,20.226),(4.032,.292,.246),'cedar')
        box((0,15.89,.25),(4.525,2.623,.5),'stone')
        for s in (-1,1):
            box((0,15.89+s*1.219,1.198),(4.49,.21,1.531),'oldgold')
            box((s*2.17,15.89,1.198),(.171,2.48,1.531),'oldgold')
        box((0,15.89,1.157),(4.22,2.25,1.298),'water')
        light((2.381,17.64,23.91),0,1057,2.5)
        light((-2.52,17.07,3.082),1,198,1.341)
        for z in (5,10,15):light((0,16.83,z),0,250,3.,False)
    with batch('CisternWater',(0,11.1,20.99)):
        box((0,11.1,21.526),(5.396,3.29,1.066),'water')
    with at(T(*trunnion)):
        with batch('HoistBearings'):winch.bearings()
        with batch('BucketFork'):winch.fork(driver,handle_start)
    with at(T(*axle)):
        with batch('Windlass'):winch.wheel()
    with at(T(0,15.423,3.43)):
        with batch('Bucket'):winch.pail()
        with batch('Bail'):winch.bail()
        with batch('BucketWater'):
            rod((0,0,.366),(0,0,.413),.444,'water',72)
    core.info['winch']={'axle':webloc(axle),'bucket':webloc((0,15.423,3.43)),'maxHeight':23.72,'minHeight':1.139,
        'hinge':webloc(trunnion),'journal':[0,-.243,.089],'driver':webloc(driver),'radius':.657,'bow':1.044,
        'grip':[2.123,.601*cos(handle_start),.601*sin(handle_start)],'handleStart':handle_start}
def acrobats():
    import mast_trim
    core.new_collection('31 | 棘盆与纸人')
    for s in (-1,1):
        x=s*22.9;y=-15
        with batch('Mast_L' if s<0 else 'Mast_R'):
            rod((x,y,0),(x,y,37.59),.235,'vermilion',40,.082)
            rod((x,y,0),(x,y,.85),.58,'oldgold',36,.33)
            for j in range(19):
                z=1.647+j*1.926
                rod((x,y,z),(x,y,z+.21),.286-.007*j,'gold',28)
                point((x,y-.301,z+.094),.13,1)
            ball((x,y,37.614),.209,'gilt',19,12)
            mast_trim.cap(x,y,37.614)
            for j,top in enumerate((21.22,26.35,31.89,36.703)):
                span=4.55-.43*j
                mast_trim.joints(x,y,top,j,span)
                beam((x-span,y,top),(x+span,y,top),.175,.135,'gold')
                for k in (-1,1):
                    p=(x+k*span,y,top)
                    tube([p,(x,y,top+.911)],.042,'twine',5)
                    lamp((x+k*span,y,top-.456),.316,1,(j+1)%2)
                    mast_trim.pendant(x+k*span,y,top)
                    loc=(x+k*span*.558,y,top)
                    with at(T(*loc)):
                        tag='Paper_'+str(len(core.info.get('paper',[])))
                        with batch(tag):
                            flying_figure(s,j,k)
                            # 沿用最初的场景随机序列，纸戏不改变周围挂灯、观者和光位。
                            for _ in range(3):random.random()
                        core.info.setdefault('paper',[]).append([tag,webloc((0,0,0))])
                for side in (-1,1):
                    light((x+side*span*.708,-16.669,top-1.515),1 if j%2==0 else 0,102,1.812,False)
            for j in range(6):
                a=(x,y,19.036+j*1.911);b=(x+s*(5.44+j*.361),y+3.826,9.339+j*1.21)
                if j%2==0:hanging(a,b,.966,10,.221,-1)
                else:swag(a,b,1.103,.31,'silk' if j==1 else 'teal')
            for t in range(18):
                cx=s*(11+.115*t);cy=-20.33-.993*t
                for k in (-1,1):
                    rod((cx-.196*k,cy,.017),(cx+.257*k,cy+.279,.667),.048,'bamboo',6,.018)
                rod((cx,cy,.501),(cx+s*.115,cy-1.05,.501),.039,'twine',5)
        for i in range(10):
            join_crowd(s*rand(7.931,10.645),rand(-31,-20),0,rand(.94,1.013),pi+s*.64,randint(0,11))

